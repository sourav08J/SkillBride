from .models import User


def mutual_skill_pair(a, b):
    """Return (a's teach link, b's teach link) when both students teach what the other wants."""
    a_teaches = {link.skill_id: link for link in a.skills if link.direction == 'teach'}
    a_learns = {link.skill_id for link in a.skills if link.direction == 'learn'}
    b_teaches = {link.skill_id: link for link in b.skills if link.direction == 'teach'}
    b_learns = {link.skill_id for link in b.skills if link.direction == 'learn'}

    a_to_b = [a_teaches[sid] for sid in sorted(a_teaches.keys() & b_learns)]
    b_to_a = [b_teaches[sid] for sid in sorted(b_teaches.keys() & a_learns)]
    if not a_to_b or not b_to_a:
        return None

    # Prefer skills where both teachers report higher proficiency; IDs make ties stable.
    return max(
        ((mine, theirs) for mine in a_to_b for theirs in b_to_a),
        key=lambda pair: (pair[0].proficiency + pair[1].proficiency,
                          -pair[0].skill_id, -pair[1].skill_id),
    )


def score_pair(a, b):
    pair = mutual_skill_pair(a, b)
    if not pair:
        return None

    mine, theirs = pair
    proficiency_score = ((mine.proficiency + theirs.proficiency) / 10) * 25
    slots_a = {(slot.weekday, slot.start_hour) for slot in a.availability}
    slots_b = {(slot.weekday, slot.start_hour) for slot in b.availability}
    availability_score = min(1, len(slots_a & slots_b) / 3) * 15 if slots_a and slots_b else 0
    return round(60 + proficiency_score + availability_score)


def recommendations(user, limit=30):
    candidates = User.query.filter(User.id != user.id, User.is_active_account.is_(True)).all()
    result = []
    for candidate in candidates:
        pair = mutual_skill_pair(user, candidate)
        if not pair:
            continue
        score = score_pair(user, candidate)
        if score is not None:
            result.append((candidate, score, pair[0], pair[1]))
    return sorted(result, key=lambda row: (-row[1], row[0].name.lower()))[:limit]
