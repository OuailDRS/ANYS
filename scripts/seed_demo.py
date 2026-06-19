"""Seed demo data for Annys."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
from memory.store import MemoryStore

def seed_demo():
    """Create demo conversations."""
    store = MemoryStore()
    
    # Create a user
    store.get_or_create_user("demo_user", "fr")
    
    # Session 1: Stress at work
    sid1 = store.create_session("demo_user")
    store.add_message(sid1, "patient", "Bonjour, je suis tres stresse par mon travail en ce moment.")
    store.add_message(sid1, "assistant", "Je vous comprends. Le stress au travail peut etre difficile a gerer. Pouvez-vous me dire ce qui vous stresse particulierement?")
    store.add_message(sid1, "patient", "Jai trop de deadlines et je n arrive pas a suivre.")
    store.add_message(sid1, "assistant", "Cest effectivement une situation difficile. Essayez de prioriser vos taches une par une. Souvenez-vous que vous faites de votre mieux.")
    store.update_session_summary(sid1, "Patient souffre de stress professionnel lie aux deadlines. Discussion sur la priorisation des taches.")
    store.end_session(sid1)
    
    # Session 2: General anxiety
    sid2 = store.create_session("demo_user")
    store.add_message(sid2, "patient", "Je me sens anxieux sans raison particuliere.")
    store.add_message(sid2, "assistant", "L anxiete peut parfois surgir sans raison apparente. Cest un sentiment humain normal. Essayez de prendre quelques respirations profondes avec moi.")
    store.add_message(sid2, "patient", "Merci, ca va un peu mieux.")
    store.add_message(sid2, "assistant", "Je suis content que cela vous aide. Noubliez pas que les moments difficiles sont temporaires. Prenez soin de vous.")
    store.update_session_summary(sid2, "Patient anxiete generale. Techniques de respiration suggerees. Reponse positive.")
    store.end_session(sid2)
    
    print("Demo data seeded successfully!");
    print(f"  - User: demo_user (fr)");
    print(f"  - Session 1: {sid1} (stress au travail)");
    print(f"  - Session 2: {sid2} (anxiete generale)");

if __name__ == "__main__":
    seed_demo()