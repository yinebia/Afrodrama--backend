import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from supabase import create_client, Client

app = FastAPI(title="AfroDrama Studio API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.environ.get("SUPABASE_SERVICE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)

class SceneRequest(BaseModel):
    user_id: str
    dialogue: str
    visual_prompt: str

@app.get("/")
def health_check():
    return {"status": "online", "service": "AfroDrama Studio Backend"}

@app.get("/credits/{user_id}")
def get_credits(user_id: str):
    res = supabase.table("profiles").select("credits").eq("id", user_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="User profile not found")
    return {"credits": res.data[0]["credits"]}

@app.post("/generate-scene")
def generate_scene(req: SceneRequest):
    user_res = supabase.table("profiles").select("credits").eq("id", req.user_id).execute()
    if not user_res.data:
        raise HTTPException(status_code=404, detail="User not found")

    credits = user_res.data[0]["credits"]
    if credits < 1:
        raise HTTPException(status_code=402, detail="Insufficient credits")

    supabase.table("profiles").update({"credits": credits - 1}).eq("id", req.user_id).execute()

    scene_data = {
        "user_id": req.user_id,
        "dialogue": req.dialogue,
        "visual_prompt": req.visual_prompt,
        "status": "queued"
    }
    scene_res = supabase.table("scenes").insert(scene_data).execute()
    return {"message": "Scene queued", "remaining_credits": credits - 1, "scene": scene_res.data[0]}
