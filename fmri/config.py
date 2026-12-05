"""Settings shared by the fMRI alignment pipeline."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)

SUBJECTS = ["M02", "M04", "M07", "M15", "P01"]          # Pereira 2018 subjects with both sentence experiments
EXPS = ["384sentences", "243sentences"]

REGIONS = ["prefrontal", "broca", "motor", "somato", "parietal", "temporal", "occipital", "cerebellum"]   # brain order
HEMI = "_L"                                              # the Minecraft brain lights the left hemisphere

# AAL label stems per region (hemisphere suffix added from HEMI). Cingulum_Mid and the basal ganglia,
# thalamus and amygdala have no region in the build and are left out.
AAL = {
    "prefrontal": ["Frontal_Sup", "Frontal_Mid", "Frontal_Sup_Orb", "Frontal_Mid_Orb", "Frontal_Inf_Orb",
                   "Frontal_Med_Orb", "Frontal_Sup_Medial", "Rectus", "Olfactory", "Cingulum_Ant"],
    "broca": ["Frontal_Inf_Oper", "Frontal_Inf_Tri", "Rolandic_Oper"],
    "motor": ["Precentral", "Supp_Motor_Area", "Paracentral_Lobule"],
    "somato": ["Postcentral"],
    "parietal": ["Parietal_Sup", "Parietal_Inf", "SupraMarginal", "Angular", "Precuneus", "Cingulum_Post"],
    "temporal": ["Temporal_Sup", "Temporal_Mid", "Temporal_Inf", "Temporal_Pole_Sup", "Temporal_Pole_Mid",
                 "Heschl", "Hippocampus", "ParaHippocampal", "Fusiform", "Insula"],
    "occipital": ["Calcarine", "Cuneus", "Lingual", "Occipital_Sup", "Occipital_Mid", "Occipital_Inf"],
    "cerebellum": ["Cerebelum_Crus1", "Cerebelum_Crus2", "Cerebelum_3", "Cerebelum_4_5", "Cerebelum_6",
                   "Cerebelum_7b", "Cerebelum_8", "Cerebelum_9", "Cerebelum_10"],
}

MODEL = "gpt2"                                           # HuggingFace id; any causal LM with hidden states works
LAYER = 0                                                # hidden-state layer, mean-pooled (sweep: layer 0 best, out/sweep.txt)
K = 8                                                    # PCA dimensions imported into the world (redstone inputs)
FOLDS = 5

# Redstone number formats (the physical neuron in hw/neuron.py has 5-bit weights and a 6-bit bias; this needs one more of each)
IN_BITS = 4                                              # inputs 0..15
W_BITS = 6                                               # signed weights -32..31 (5 bits lost too much: winner acc 17.9% vs 20.5%)
B_BITS = 8                                               # signed bias -128..127

# Minecraft bridge placeholders
RCON_HOST, RCON_PORT, RCON_PASSWORD = "127.0.0.1", 25599, "CHANGE_ME"
