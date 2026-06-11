from pydantic import BaseModel


#Pydantic Model
class chatrequest(BaseModel):
    message : str
    session_id : str


#pydantic model for user's authentication
class userrequest(BaseModel):
    username : str
    password : str

