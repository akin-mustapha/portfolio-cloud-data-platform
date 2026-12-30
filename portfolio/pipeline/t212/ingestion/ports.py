from typing import Protocol, Any

from pydantic import BaseModel


class APISecret(BaseModel):
    secret_id: str
    api_token: str
    secret_token: str
    
    
class Secret(Protocol):
    def get(self, secret_id: str) -> APISecret:
      """
      Fetch API tokens from AWS Secrets Manager.
      """
      raise NotImplementedError

  
class Loader(Protocol):
    def load(self, data: list[Any]) -> None:
        raise NotImplementedError
