"""Official-syllabus mock question banks for the 24 non-public/new/practical national certifications."""
from __future__ import annotations

from .group_bio_const_res import MOCK_BANKS as BIO_CONST_RES_BANKS
from .group_it_elec import MOCK_BANKS as IT_ELEC_BANKS
from .group_life_craft import MOCK_BANKS as LIFE_CRAFT_BANKS
from .group_robot_mech import MOCK_BANKS as ROBOT_MECH_BANKS

ALL_MOCK_BANKS: dict[str, dict] = {
    **IT_ELEC_BANKS,
    **ROBOT_MECH_BANKS,
    **BIO_CONST_RES_BANKS,
    **LIFE_CRAFT_BANKS,
}
