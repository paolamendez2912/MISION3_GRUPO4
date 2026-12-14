# Registro de tickets de soporte (reclamos) con persistencia en memoria.

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Callable

MIN_MESSAGE_LENGTH = 10


@dataclass(frozen=True)
class ComplaintData:
    name: str
    email: str
    message: str
    channel: str
    is_premium: bool
    previous_tickets: int
    language: str
    created_at: datetime


@dataclass(frozen=True)
class Ticket:
    id: str
    name: str
    email: str
    message: str
    channel: str
    is_premium: bool
    previous_tickets: int
    language: str
    created_at: datetime
    priority: str
    auto_reply: str


class TicketService:
    def __init__(self, clock: Callable[[], datetime]) -> None:
        self._clock = clock
        self._tickets: list[Ticket] = []
        self._counter = 0

    def tickets_for(self, email: str) -> list[Ticket]:
        return [ticket for ticket in self._tickets if ticket.email == email]

    def submit_complaint(
        self,
        name: str,
        email: str,
        message: str,
        channel: str = "web",
        is_premium: bool = False,
        language: str = "es",
    ) -> Ticket:
        previous_tickets = len(self.tickets_for(email))
        created_at = self._clock()
        return self._register_ticket(
            ComplaintData(name, email, message, channel, is_premium, previous_tickets, language, created_at)
        )

    def _register_ticket(self, data: ComplaintData) -> Ticket:
        self._validate(data)
        priority = self._compute_priority(data)
        self._counter += 1
        ticket_id = f"CHEAP-{self._counter:04d}"
        auto_reply = self._auto_reply(data.language, priority)

        ticket = Ticket(
            id=ticket_id,
            name=data.name,
            email=data.email,
            message=data.message,
            channel=data.channel,
            is_premium=data.is_premium,
            previous_tickets=data.previous_tickets,
            language=data.language,
            created_at=data.created_at,
            priority=priority,
            auto_reply=auto_reply,
        )
        self._tickets.append(ticket)
        return ticket

    def _validate(self, data: ComplaintData) -> None:
        if not data.name.strip():
            raise ValueError("El nombre no puede estar vacio")
        if "@" not in data.email:
            raise ValueError("El email no es valido")
        if len(data.message.strip()) < MIN_MESSAGE_LENGTH:
            raise ValueError("El mensaje es demasiado corto")

    def _compute_priority(self, data: ComplaintData) -> str:
        if (
            data.is_premium
            or "urgente" in data.message.lower()
            or "reembolso" in data.message.lower()
            or self._is_angry(data.message)
        ):
            return "alta"
        if data.previous_tickets > 3:
            return "media"
        return "baja"

    def _is_angry(self, message: str) -> bool:
        return message.count("!") >= 3 or message.isupper()

    def _auto_reply(self, language: str, priority: str) -> str:
        if language == "en":
            replies = {
                "critica": "We have received your request. A priority specialist is reviewing your case immediately.",
                "alta": "We have received your request and assigned it high priority. Our team will contact you shortly.",
                "media": "We have received your request. Thank you for your patience; an agent will review it soon.",
                "baja": "We have received your request. It has been added to our queue and will be addressed in order of arrival.",
            }
        else:
            replies = {
                "critica": "Hemos recibido tu solicitud. Un especialista prioritario esta revisando tu caso de inmediato.",
                "alta": "Hemos recibido tu solicitud con prioridad alta. Nuestro equipo se pondra en contacto contigo a la brevedad.",
                "media": "Hemos recibido tu solicitud. Agradecemos tu paciencia; un agente la revisara pronto.",
                "baja": "Hemos recibido tu solicitud. Ha sido ingresada a nuestra cola de atencion y sera gestionada por orden de llegada.",
            }
        return replies[priority]