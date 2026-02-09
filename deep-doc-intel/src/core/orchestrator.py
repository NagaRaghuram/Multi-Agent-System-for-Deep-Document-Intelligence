import json
from typing import List
from src.core.types import FinalOutput, DocumentMetadata, SummarySection, ActionItem, RiskItem
from src.core.memory import MemoryManager
from src.core.scanner import ContextScanner
from src.agents.summary import SummaryAgent
from src.agents.action import ActionAgent
from src.agents.risk import RiskAgent
from src.utils.chunking import TextChunker

class Orchestrator:
    def __init__(self):
        self.scanner = ContextScanner(None) # Scanner doesn't need memory initially

    def process_document(self, file_path: str) -> FinalOutput:
        print(f"Loading {file_path}...")
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()

        # 1. Context Scanning (Pre-read)
        # In a real app, we might just take the first 2000 chars
        initial_chunk = text[:2000]
        print("Running Context Scanner...")
        context_str = self.scanner.run(initial_chunk)
        try:
            context_data = json.loads(context_str)
        except json.JSONDecodeError:
             # Fallback for mock/error
            context_data = {"document_type": "Unknown", "primary_entities": [], "temporal_context": {}, "glossary": {}}

        # Initialize Memory
        metadata = DocumentMetadata(
            filename=file_path.split('\\')[-1],
            ingestion_date="2023-10-27", # Mock
            detected_type=context_data.get("document_type", "Unknown")
        )
        memory = MemoryManager(metadata)
        
        # Populate Memory
        for entity in context_data.get("primary_entities", []):
            memory.add_entity(entity.get("name"), entity.get("type"))
        for k, v in context_data.get("temporal_context", {}).items():
            memory.set_temporal_context(k, v)
        
        memory.lock()
        print("Memory Initialized and Locked.")

        # 2. Chunking
        chunks = TextChunker.split_text(text)
        print(f"Split document into {len(chunks)} chunks.")

        # 3. Agent Execution
        summary_agent = SummaryAgent(memory)
        action_agent = ActionAgent(memory)
        risk_agent = RiskAgent(memory)

        all_actions = []
        all_risks = []
        summary_parts = []

        for i, chunk in enumerate(chunks):
            print(f"Processing Chunk {i+1}/{len(chunks)}...")
            
            # Run Agents (Sequentially for this prototype, Parallel in real prod)
            s_out = summary_agent.run(chunk)
            a_out = action_agent.run(chunk)
            r_out = risk_agent.run(chunk)

            summary_parts.append(s_out)
            
            try:
                actions = json.loads(a_out)
                # Naive conversion to Pydantic models
                for a in actions:
                    all_actions.append(ActionItem(**a))
            except:
                print("Failed to parse Action JSON")

            try:
                risks = json.loads(r_out)
                for r in risks:
                    all_risks.append(RiskItem(**r))
            except:
                print("Failed to parse Risk JSON")

        # 4. Aggregation (Simplistic for prototype)
        final_summary = SummarySection(
            intent="Extracted from aggregation",
            key_decisions=[], 
            constraints=[],
            narrative="\n".join(summary_parts)
        )

        return FinalOutput(
            meta=metadata,
            summary=final_summary,
            actions=all_actions,
            risks=all_risks
        )
