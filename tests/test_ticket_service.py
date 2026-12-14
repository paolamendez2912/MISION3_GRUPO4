import pytest

VALID_MESSAGE = "Tengo un problema con el servicio, por favor ayuden."


def _submit(ticket_service, message=VALID_MESSAGE, email="ana@example.com", **kwargs):
    return ticket_service.submit_complaint("Ana", email, message, **kwargs)


def test_ticket_ids_increment(ticket_service):
    assert _submit(ticket_service).id == "CHEAP-0001"
    assert _submit(ticket_service).id == "CHEAP-0002"


@pytest.mark.parametrize(
    "name, email, message",
    [
        ("   ", "ana@example.com", VALID_MESSAGE),
        ("Ana", "ana-sin-arroba.com", VALID_MESSAGE),
        ("Ana", "ana@example.com", "corto"),
    ],
)
def test_invalid_complaint_raises_value_error(ticket_service, name, email, message):
    with pytest.raises(ValueError):
        ticket_service.submit_complaint(name, email, message)


def test_default_priority_is_low_with_spanish_reply(ticket_service):
    ticket = _submit(ticket_service)
    assert ticket.priority == "baja"
    assert (
        ticket.auto_reply
        == "Hemos recibido tu solicitud. Ha sido ingresada a nuestra cola de atencion y sera gestionada por orden de llegada."
    )


def test_premium_gets_high_priority(ticket_service):
    assert _submit(ticket_service, is_premium=True).priority == "alta"


def test_urgent_message_gets_high_priority(ticket_service):
    assert _submit(ticket_service, "Esto es URGENTE, necesito ayuda ya.").priority == "alta"


def test_angry_message_with_exclamation_marks_gets_high_priority(ticket_service):
    assert _submit(ticket_service, "Esto no funciona!!!").priority == "alta"
    assert _submit(ticket_service, "Esto no funciona!!", email="otro@example.com").priority == "baja"


def test_all_caps_message_gets_high_priority(ticket_service):
    assert _submit(ticket_service, "NADA FUNCIONA EN ESTA APP").priority == "alta"


def test_more_than_three_previous_tickets_gets_medium_priority(ticket_service):
    for _ in range(3):
        _submit(ticket_service)
    assert _submit(ticket_service).priority == "baja"  # 3 anteriores
    assert _submit(ticket_service).priority == "media"  # 4 anteriores


def test_english_auto_replies(ticket_service):
    assert "queue" in _submit(ticket_service, language="en").auto_reply
    assert "high priority" in _submit(ticket_service, is_premium=True, language="en").auto_reply
    for _ in range(2):
        _submit(ticket_service)
    assert "patience" in _submit(ticket_service, language="en").auto_reply


def test_tickets_for_filters_by_email(ticket_service):
    _submit(ticket_service)
    _submit(ticket_service, email="beto@example.com")
    _submit(ticket_service)
    assert len(ticket_service.tickets_for("ana@example.com")) == 2
    assert ticket_service.tickets_for("nadie@example.com") == []