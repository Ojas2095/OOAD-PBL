"""Populate comprehensive Object-Oriented Modeling & Design Knowledge Graph."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from diris.db.models import Chunk, Document, Entity, EntityMention, Relationship, User
from diris.db.session import SessionLocal
from diris.vectorstore import get_entity_index

OOAD_ENTITIES = [
    # Models
    ("Class Model", "MODEL", "Captures the static structure of a system by characterizing objects and relationships."),
    ("State Model", "MODEL", "Captures the temporal, dynamic aspects of a system and how state changes over time."),
    ("Interaction Model", "MODEL", "Describes interactions among objects, data flow, and control flow in a system."),

    # Core OO Concepts
    ("Object", "CONCEPT", "A discrete entity with well-defined boundaries, identity, state, and behavior."),
    ("Class", "CONCEPT", "A description of a group of objects with similar properties, relationships, and behavior."),
    ("Attribute", "CONCEPT", "A named property of a class describing a range of values that instances may hold."),
    ("Operation", "CONCEPT", "A function or transformation that may be applied to or by objects in a class."),
    ("Identity", "CONCEPT", "The distinguishing property of an object that makes it unique from all other objects."),
    ("State", "CONCEPT", "A condition or situation in the life of an object satisfying some condition or waiting for an event."),
    ("Behavior", "CONCEPT", "The observable actions and reactions of an object over time."),

    # Class Modeling & Relationships
    ("Link", "CONCEPT", "A physical or conceptual connection between objects, an instance of an association."),
    ("Association", "CONCEPT", "A description of a group of links between classes with common structure and semantics."),
    ("Association Class", "CONCEPT", "An association that is also a class, allowing links to carry attributes and operations."),
    ("Multiplicity", "CONCEPT", "Specifies how many instances of one class may relate to a single instance of another class."),
    ("Aggregation", "CONCEPT", "A 'part-whole' or 'a-part-of' relationship where the whole contains parts."),
    ("Composition", "CONCEPT", "A strong form of aggregation where parts live and die with the whole (coincident lifetime)."),
    ("Generalization", "CONCEPT", "The relationship between a class and one or more refined versions (subclasses)."),
    ("Superclass", "CONCEPT", "A generalized class that shares common features with refined subclasses."),
    ("Subclass", "CONCEPT", "A specialization of a superclass that inherits attributes, operations, and associations."),
    ("Inheritance", "CONCEPT", "The mechanism by which specialized classes acquire features from general classes."),
    ("Polymorphism", "CONCEPT", "The ability of different classes to respond to the same operation in different ways."),
    ("Abstract Class", "CONCEPT", "A class that has no direct instances but serves as a superclass for other classes."),

    # State Modeling
    ("State Diagram", "DIAGRAM", "A graph whose nodes are states and whose directed arcs are transitions triggered by events."),
    ("Event", "CONCEPT", "An occurrence at a point in time, such as a user input or a timer signal."),
    ("Transition", "CONCEPT", "A change from one state to another triggered by an event."),
    ("Guard Condition", "CONCEPT", "A boolean condition that must be true for a transition to fire."),
    ("Action", "CONCEPT", "An instantaneous operation associated with an event or transition."),
    ("Activity", "CONCEPT", "An ongoing operation within a state that takes time to complete."),

    # Interaction Modeling
    ("Use Case", "CONCEPT", "A specification of a sequence of actions that a system performs to yield an observable result to an actor."),
    ("Actor", "CONCEPT", "An external entity (user, device, external system) that interacts with a system."),
    ("Scenario", "CONCEPT", "A specific sequence of events and actions exchanged between actors and the system."),
    ("Sequence Diagram", "DIAGRAM", "A diagram showing interactions arranged in time sequence across collaborating objects."),
    ("Activity Diagram", "DIAGRAM", "A flowchart-like diagram that shows the flow of control and data across activities."),

    # System Architecture & ATM Case Study (Chapter 19)
    ("System", "CONCEPT", "An organized collection of collaborating components and subsystems."),
    ("Subsystem", "CONCEPT", "A major functional partition of a system that groups related classes and components."),
    ("Package", "CONCEPT", "A general-purpose grouping mechanism for organizing UML elements into groups."),
    ("ATM System", "CASE_STUDY", "The automated teller machine network case study used throughout the textbook."),
    ("Card Reader", "COMPONENT", "ATM hardware component responsible for reading user ATM card data."),
    ("Cash Dispenser", "COMPONENT", "ATM hardware component that safely dispenses cash to customers."),
    ("User Interface", "COMPONENT", "The display and keypad through which a customer interacts with an ATM."),
    ("Consortium", "ORGANIZATION", "The central clearing network coordinating transactions between ATM stations and banks."),
    ("Bank", "ORGANIZATION", "Financial institution holding customer accounts and validating transaction authorization."),
    ("Account", "CONCEPT", "Financial record holding customer balance and processing debit/credit transactions."),
    ("Customer", "ACTOR", "An individual holding an ATM card who performs banking transactions."),
    ("Transaction", "CONCEPT", "An atomic unit of work representing a cash withdrawal, deposit, or balance inquiry."),
    ("Card", "CONCEPT", "A physical token with magnetic stripe or chip identifying a bank customer account."),
]

OOAD_RELATIONSHIPS = [
    # Model viewpoints
    ("Class Model", "captures_static_structure_of", "System"),
    ("State Model", "captures_dynamic_behavior_of", "System"),
    ("Interaction Model", "captures_collaborations_in", "System"),

    # Object & Class foundations
    ("Object", "is_an_instance_of", "Class"),
    ("Object", "has_property", "Identity"),
    ("Object", "holds_current", "State"),
    ("Object", "exhibits", "Behavior"),
    ("Class", "defines_attributes_for", "Object"),
    ("Class", "defines_operations_for", "Object"),
    ("Attribute", "describes_property_of", "Class"),
    ("Operation", "defines_behavior_of", "Class"),

    # Relationships & Class Modeling
    ("Link", "is_an_instance_of", "Association"),
    ("Association", "connects_collaborating", "Class"),
    ("Association Class", "attaches_attributes_to", "Association"),
    ("Association Class", "functions_as", "Class"),
    ("Multiplicity", "specifies_cardinality_of", "Association"),
    ("Aggregation", "is_part_whole_form_of", "Association"),
    ("Composition", "is_strong_lifecycle_form_of", "Aggregation"),
    ("Generalization", "organizes_hierarchies_between", "Superclass"),
    ("Generalization", "organizes_hierarchies_between", "Subclass"),
    ("Subclass", "inherits_features_from", "Superclass"),
    ("Subclass", "specializes", "Superclass"),
    ("Abstract Class", "acts_as_superclass_for", "Subclass"),
    ("Inheritance", "enables_code_reuse_in", "Generalization"),
    ("Polymorphism", "allows_multiple_implementations_of", "Operation"),

    # State Modeling
    ("State Diagram", "specifies_lifecycle_behavior_of", "Class"),
    ("State", "represents_condition_during_lifetime_of", "Object"),
    ("Event", "triggers_transition_between", "State"),
    ("Transition", "moves_object_between", "State"),
    ("Guard Condition", "enables_or_blocks", "Transition"),
    ("Action", "executes_instantaneously_on", "Transition"),
    ("Activity", "executes_during_state", "State"),

    # Interaction Modeling
    ("Use Case", "specifies_service_for", "Actor"),
    ("Actor", "initiates_interaction_with", "System"),
    ("Scenario", "is_execution_instance_of", "Use Case"),
    ("Sequence Diagram", "visualizes_time_ordered_messages_among", "Object"),
    ("Activity Diagram", "coordinates_control_flow_across", "Activity"),

    # Architecture & ATM Case Study
    ("System", "decomposed_into", "Subsystem"),
    ("Package", "groups_related_elements_in", "Class Model"),
    ("ATM System", "composed_of_subsystem", "Card Reader"),
    ("ATM System", "composed_of_subsystem", "Cash Dispenser"),
    ("ATM System", "composed_of_subsystem", "User Interface"),
    ("ATM System", "communicates_with", "Consortium"),
    ("Consortium", "routes_transactions_to", "Bank"),
    ("Bank", "manages_customer", "Account"),
    ("Customer", "owns_and_inserts", "Card"),
    ("Customer", "initiates", "Transaction"),
    ("Transaction", "updates_balance_of", "Account"),
]


def run():
    with SessionLocal() as db:
        user = db.query(User).filter(User.email == "admin@diris.local").first()
        doc = db.query(Document).filter(Document.user_id == user.id).first()
        if not user or not doc:
            print("Error: admin user or document not found.")
            return

        print("Clearing out noisy reviewer preface entities...")
        # Clear out existing entities and relationships for clean OOAD ontology
        db.query(Relationship).filter(Relationship.user_id == user.id).delete()
        db.query(EntityMention).filter(EntityMention.document_id == doc.id).delete()
        db.query(Entity).filter(Entity.user_id == user.id).delete()
        db.commit()

        chunks = db.query(Chunk).filter(Chunk.document_id == doc.id).all()
        chunk_map = {c.id: c.content.lower() for c in chunks}

        # 1. Create entities
        entity_records = {}
        for name, etype, desc in OOAD_ENTITIES:
            ent = Entity(
                user_id=user.id,
                canonical_name=name,
                normalized_name=name.lower().strip(),
                type=etype,
                description=desc,
            )
            db.add(ent)
            db.flush()
            entity_records[name] = ent

            # Link mentions to matching chunks in the textbook
            term_lower = name.lower()
            matched_cids = [cid for cid, content in chunk_map.items() if term_lower in content]
            for cid in matched_cids[:15]:  # top 15 mentions per entity
                db.add(
                    EntityMention(
                        entity_id=ent.id,
                        chunk_id=cid,
                        document_id=doc.id,
                        surface_text=name,
                    )
                )

        db.commit()
        print(f"Created {len(entity_records)} OOAD & UML entities and mentions.")

        # 2. Create relationships
        created_rels = 0
        for src_name, rel_type, tgt_name in OOAD_RELATIONSHIPS:
            src_ent = entity_records.get(src_name)
            tgt_ent = entity_records.get(tgt_name)
            if src_ent and tgt_ent:
                mention = db.query(EntityMention).filter(EntityMention.entity_id == src_ent.id).first()
                rel_chunk_id = mention.chunk_id if mention else chunks[0].id
                rel = Relationship(
                    user_id=user.id,
                    source_entity_id=src_ent.id,
                    target_entity_id=tgt_ent.id,
                    type=rel_type,
                    evidence=f"Textbook principle linking {src_name} and {tgt_name}.",
                    confidence=0.98,
                    document_id=doc.id,
                    chunk_id=rel_chunk_id,
                )
                db.add(rel)
                created_rels += 1

        db.commit()
        print(f"Created {created_rels} semantic relationships in the Knowledge Graph.")

        # 3. Upsert entities into ChromaDB entity index for semantic query resolution
        entity_index = get_entity_index()
        ents = db.query(Entity).filter(Entity.user_id == user.id).all()
        entity_index.upsert(
            ids=[str(e.id) for e in ents],
            texts=[f"{e.canonical_name}: {e.description or ''}" for e in ents],
            metadatas=[{"user_id": user.id, "type": e.type, "name": e.canonical_name} for e in ents],
        )
        print("Updated ChromaDB entity index with OOAD & UML concepts.")


if __name__ == "__main__":
    run()
