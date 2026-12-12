"""Adapter patterni: agregatorning eski (XML) va yangi (JSON) API'larini
bitta AggregatorGateway interfeysiga moslashtiradi."""
import json
import xml.etree.ElementTree as ET
from abc import ABC, abstractmethod
from datetime import date
from typing import Dict

from .errors import AggregatorTimeout, InvalidMessageError
from .models import Booking, Guest, Room


def _required(value, name: str):
    """Tashqi xabarda majburiy maydon bo'sh bo'lmasligini tekshiradi."""
    if value is None or not str(value).strip():
        raise ValueError(f"'{name}' maydoni yo'q")
    return value


class AggregatorGateway(ABC):
    """Target: tizim ishlatadigan yagona interfeys."""

    @abstractmethod
    def push_availability(self, room_no: int, check_in: date, check_out: date) -> bool:
        ...

    @abstractmethod
    def receive_booking(self, message: str) -> Booking:
        ...


class LegacyClientV1:
    """Adaptee: eski agregator mijozi, XML bilan ishlaydi."""

    def __init__(self, slow: bool = False):
        self.slow = slow

    def send(self, xml: str) -> str:
        if self.slow:
            raise TimeoutError("10 soniyada javob kelmadi")
        return "<ok/>"


class ClientV2:
    """Adaptee: yangi agregator mijozi, JSON bilan ishlaydi."""

    def __init__(self, slow: bool = False):
        self.slow = slow

    def send(self, payload: dict) -> dict:
        if self.slow:
            raise TimeoutError("10 soniyada javob kelmadi")
        return {"status": "ok"}


class AggregatorAdapterV1(AggregatorGateway):
    def __init__(self, client: LegacyClientV1, rooms: Dict[int, Room]):
        self.client = client
        self.rooms = rooms

    def push_availability(self, room_no, check_in, check_out):
        xml = (f"<availability><room>{room_no}</room>"
               f"<from>{check_in.isoformat()}</from><to>{check_out.isoformat()}</to></availability>")
        try:
            self.client.send(xml)
        except TimeoutError as exc:
            raise AggregatorTimeout(str(exc)) from exc
        return True

    def receive_booking(self, message):
        upper = message.upper()
        if "<!DOCTYPE" in upper or "<!ENTITY" in upper:
            raise InvalidMessageError("XML xabarda DOCTYPE/ENTITY taqiqlangan")
        try:
            root = ET.fromstring(message)
            return Booking(
                booking_id=0,
                guest=Guest(0, _required(root.findtext("guest"), "guest")),
                room=self.rooms[int(_required(root.findtext("room"), "room"))],
                check_in=date.fromisoformat(_required(root.findtext("checkin"), "checkin")),
                check_out=date.fromisoformat(_required(root.findtext("checkout"), "checkout")),
                source="agregator-v1",
                external_id=_required(root.findtext("id"), "id"),
            )
        except (ET.ParseError, KeyError, TypeError, ValueError) as exc:
            raise InvalidMessageError(f"Noto'g'ri XML xabar: {exc!r}") from exc


class AggregatorAdapterV2(AggregatorGateway):
    def __init__(self, client: ClientV2, rooms: Dict[int, Room]):
        self.client = client
        self.rooms = rooms

    def push_availability(self, room_no, check_in, check_out):
        payload = {"room": room_no, "from": check_in.isoformat(), "to": check_out.isoformat()}
        try:
            self.client.send(payload)
        except TimeoutError as exc:
            raise AggregatorTimeout(str(exc)) from exc
        return True

    def receive_booking(self, message):
        try:
            data = json.loads(message)
            return Booking(
                booking_id=0,
                guest=Guest(0, _required(data["guest"]["name"], "guest.name")),
                room=self.rooms[int(data["room"])],
                check_in=date.fromisoformat(data["dates"]["from"]),
                check_out=date.fromisoformat(data["dates"]["to"]),
                source="agregator-v2",
                external_id=_required(data["booking_id"], "booking_id"),
            )
        except (KeyError, TypeError, ValueError) as exc:  # JSONDecodeError ham ValueError
            raise InvalidMessageError(f"Noto'g'ri JSON xabar: {exc!r}") from exc
