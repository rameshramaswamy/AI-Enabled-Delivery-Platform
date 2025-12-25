from abc import ABC, abstractmethod

class ICommunicationConnector(ABC):
    @abstractmethod
    async def send(self, recipient_id: str, content: str, subject: str = None) -> bool:
        pass

    @abstractmethod
    async def check_replies(self, recipient_id: str) -> Optional[str]:
        pass