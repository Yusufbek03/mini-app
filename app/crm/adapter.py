from abc import ABC, abstractmethod
from app.db.models import Customer, Order
import logging

class CRMAdapter(ABC):
    @abstractmethod
    async def upsert_contact(self, customer: Customer) -> str:
        """Saves or updates a contact in the CRM and returns the CRM contact ID."""
        pass

    @abstractmethod
    async def push_order(self, order: Order, contact_id: str) -> bool:
        """Pushes an order to the CRM associated with the given contact ID."""
        pass

class CustomCRMAdapter(CRMAdapter):
    async def upsert_contact(self, customer: Customer) -> str:
        # Mock CRM interaction
        logging.info(f"Upserting contact to CRM: {customer.telegram_id}")
        return f"CRM_{customer.telegram_id}"

    async def push_order(self, order: Order, contact_id: str) -> bool:
        # Mock CRM interaction
        logging.info(f"Pushing order {order.id} to CRM for contact {contact_id}")
        return True
