"""POS lifecycle limited to dedicated, non-cash QA registers."""


def ensure_open_pos_session(page):
    from run_campaign import records
    from run_purchase_batch import rpc

    configs = records(page, "pos.config", [["name", "=", "QA-RUN POS AISLADO"]],
                      "name current_session_id cash_control payment_method_ids")
    if len(configs) != 1:
        return None, "Se requiere una configuración POS dedicada con nombre QA-RUN POS AISLADO."
    [config] = configs
    if config["cash_control"] or config["payment_method_ids"]:
        return None, "La caja dedicada necesita estar sin control de efectivo y sin métodos de pago activos."
    if config["current_session_id"]:
        session = config["current_session_id"][0]
    else:
        session = rpc(page, "pos.session", "create", {"config_id": config["id"]})
    [saved] = records(page, "pos.session", [["id", "=", session], ["config_id", "=", config["id"]]],
                      "state order_ids")
    if saved["order_ids"]:
        return None, "La sesión tiene pedidos. La prueba de caja requiere una sesión vacía."
    if saved["state"] == "opening_control":
        rpc(page, "pos.session", "action_pos_session_open", [session])
    [saved] = records(page, "pos.session", [["id", "=", session], ["config_id", "=", config["id"]]], "state")
    assert saved["state"] == "opened"
    return session, None


def pos_lifecycle(page, *, close=False):
    from run_campaign import HOST, records
    from run_purchase_batch import rpc

    session, reason = ensure_open_pos_session(page)
    if session is None:
        return "BLOCKED", reason
    if close:
        rpc(page, "pos.session", "action_pos_session_closing_control", [session])
        [saved] = records(page, "pos.session", [["id", "=", session]], "state order_ids")
        assert saved["state"] == "closed" and not saved["order_ids"]
    page.goto(f"{HOST}/odoo/pos.session/{session}")
    return "PASS", f"Sesión vacía {session} de caja QA-RUN aislada {'abierta y cerrada' if close else 'abierta y confirmada'}."
