def mask_id_card(id_card_no: str) -> str:
    if len(id_card_no) <= 8:
        return id_card_no
    return f"{id_card_no[:4]}******{id_card_no[-4:]}"
