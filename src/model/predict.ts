import metadata from "./metadata.json";
import type { PredictionRequest } from "../types/prediction";

type Encoder = { values: Record<string, number>; unknown: number };
const categories = metadata.categories as Record<string, Encoder>;
type Trees = { features: Uint16Array; jumps: Uint16Array; values: Float64Array };
let loaded: Promise<Trees> | undefined;

function trees() {
  if (!loaded) loaded = (async () => {
    const parts = await Promise.all(metadata.parts.map(async path => {
      const response = await fetch(path);
      if (!response.ok) throw new Error("Unable to load the model. Please try again.");
      return response.arrayBuffer();
    }));
    const blob = new Blob(parts);
    if (blob.size !== metadata.compressed_bytes) throw new Error("Incomplete model data.");
    const raw = await new Response(blob.stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
    if (raw.byteLength !== metadata.value_offset + metadata.node_count * 8) throw new Error("Incomplete model data.");
    return {
      features: new Uint16Array(raw, 0, metadata.node_count),
      jumps: new Uint16Array(raw, metadata.jump_offset, metadata.node_count),
      values: new Float64Array(raw, metadata.value_offset, metadata.node_count),
    };
  })().catch(error => { loaded = undefined; throw error; });
  return loaded;
}
function encode(data: PredictionRequest) {
  const location = data.location.trim().toLowerCase();
  const validTotal = data.total_floors !== null && data.total_floors > 0 && data.floor_num <= data.total_floors;
  const bands = ["under-750", "750-999", "1000-1249", "1250-1499", "1500-1999", "2000-2999", "3000-plus"];
  const band = data.area_sqft < 750 ? 0 : data.area_sqft < 1000 ? 1 : data.area_sqft < 1250 ? 2 : data.area_sqft < 1500 ? 3 : data.area_sqft < 2000 ? 4 : data.area_sqft < 3000 ? 5 : 6;
  const numeric: Record<string, number | null> = {
    area_sqft:data.area_sqft, floor_num:data.floor_num, bathroom:data.bathroom, balcony:data.balcony, bedroom_count:data.bedroom_count,
    balcony_missing:Number(data.balcony===null), total_floors:validTotal?data.total_floors:null, is_top_floor:validTotal?Number(data.floor_num===data.total_floors):null,
  };
  const input = new Float32Array(metadata.input_width);
  metadata.numeric.forEach(({name,fill,mean,scale},i)=>{input[i]=((numeric[name]??fill)-mean)/scale;});
  const fields = {Furnishing:data.furnishing, Transaction:data.transaction, Ownership:data.ownership,facing:data.facing,area_type:data.area_type,location,city_area_band:location+":"+bands[band]};
  for (const [field,value] of Object.entries(fields)) {
    const encoder=categories[field];
    const index=encoder.values[value]??encoder.unknown;
    if(index>=0)input[index]=1;
  }
  return input;
}
export async function predictLocally(data:PredictionRequest) {
  const {features,jumps,values}=await trees();
  const input=encode(data);
  let total=0;
  for(const root of metadata.roots){
    let node=root;
    while(features[node]!==65535){node+=input[features[node]]<=values[node]?1:jumps[node];}
    total+=values[node];
  }
  return Math.round(Math.max(0,Math.expm1(total/metadata.roots.length))*100)/100;
}
