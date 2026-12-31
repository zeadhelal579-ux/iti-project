import type { LocationsResponse, PredictionRequest, PredictionResponse } from "../types/prediction";
import { predictLocally } from "../model/predict";
import locations from "../assets/locations.json";

export class ApiError extends Error {
  constructor(message:string,readonly status=0){super(message);}
}
export async function fetchLocations():Promise<LocationsResponse["locations"]>{return locations;}
export async function predictPrice(data:PredictionRequest):Promise<PredictionResponse>{
  if(!locations.includes(data.location)||!(data.area_sqft>=50&&data.area_sqft<=50000))throw new ApiError("Check location and area.",422);
  return {predicted_price:await predictLocally(data)};
}
