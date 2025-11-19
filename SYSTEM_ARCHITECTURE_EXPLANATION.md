# 🚔 VikalpSahay Constable AI - Complete System Architecture Explanation

## 📋 Table of Contents
1. [Why 8000+ Lines?](#why-8000-lines)
2. [System Overview](#system-overview)
3. [Intent Classification (NLU)](#intent-classification-nlu)
4. [Entity Extraction](#entity-extraction)
5. [Context Understanding](#context-understanding)
6. [Story Consistency Checking](#story-consistency-checking)
7. [Entity-to-Field Mapping](#entity-to-field-mapping)
8. [Conversational AI (Ollama + DialogPT)](#conversational-ai)
9. [Report Generation](#report-generation)
10. [Translation System](#translation-system)
11. [Data Flow Diagram](#data-flow-diagram)

---

## Why 8000+ Lines?

The main file (`production_constable_ai.py`) is **8082 lines** because it implements a **complete, production-ready AI system** with:

### 1. **Comprehensive Edge Case Handling** (~2000 lines)
- Handles orphans, deceased parents, disabled family members
- Manages missing/declined fields intelligently
- Addresses incomplete information scenarios
- Handles story inconsistencies dynamically

### 2. **Multi-Layer Entity Extraction** (~1500 lines)
- Simple extractor (regex patterns)
- Ultimate extractor (pretrained NER + patterns)
- Context-aware mapping logic
- Field-specific validation

### 3. **Advanced Mapping Logic** (~2000 lines)
- Dynamic entity-to-field mapping based on context
- Conversation phase detection
- Smart field prioritization
- Decline detection (100+ patterns)

### 4. **Conversational AI Integration** (~1500 lines)
- Ollama integration with retry logic
- DialogPT fallback system
- Context building and prompt engineering
- Response validation and enhancement

### 5. **Report Generation** (~1000 lines)
- Ollama-based essay generation
- Template-based fallback
- 5-paragraph format enforcement
- Quality validation

### 6. **Translation System** (~500 lines)
- Sentence-by-sentence translation
- Literal element preservation
- Format maintenance

### 7. **Accuracy Validation** (~500 lines)
- Extraction accuracy calculation
- Mapping accuracy validation
- Essay accuracy checking
- System-wide metrics

---

## System Overview

```
User Input
    ↓
[1] Intent Classification (NLU Model)
    ↓
[2] Entity Extraction (Simple + Ultimate Extractors)
    ↓
[3] Context Understanding (Keyword-based scoring)
    ↓
[4] Story Consistency Check
    ↓
[5] Entity-to-Field Mapping (Context-aware)
    ↓
[6] Data Collection Update
    ↓
[7] Conversational AI Response (Ollama/DialogPT)
    ↓
[8] If Ready → Essay Generation (Ollama/Template)
    ↓
[9] Translation (NLLB - Sentence-by-sentence)
    ↓
Response to User
```

---

## 1. Intent Classification (NLU)

### **Model**: DistilBERT-based classifier
- **Location**: `comprehensive_jawab_nlu_model/checkpoint-3130`
- **Training**: 3130 steps on Hindi complaint dataset
- **Classes**: 46+ intents (greet, inform_name, inform_age, request_essay, etc.)

### **How It Works**:

```python
def _classify_intent(self, text: str) -> Tuple[int, float]:
    # 1. Tokenize input (max 512 tokens)
    inputs = self.nlu_tokenizer(text, return_tensors="pt", truncation=True, padding=True)
    
    # 2. Forward pass through DistilBERT
    with torch.no_grad():
        outputs = self.nlu_model(**inputs)
        predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
    
    # 3. Get predicted class and confidence
    predicted_class, confidence = torch.max(predictions, dim=-1)
    
    return predicted_class.item(), confidence.item()
```

### **Purpose**:
- Determines user's intent (inform, request, decline, etc.)
- Helps prioritize which entities to extract
- Guides conversation flow

### **Example**:
- Input: "मेरा नाम राम है"
- Intent: `inform_name` (class 12, confidence: 0.87)
- Action: Extract PERSON entity and map to `first_name`

---

## 2. Entity Extraction

### **Two-Layer Architecture**:

#### **Layer 1: Simple Entity Extractor** (`simple_entity_extractor.py`)
- **Method**: Regex patterns + keyword matching
- **Speed**: Fast (~10ms)
- **Coverage**: Basic entities (AGE, GENDER, MOBILE_NUMBER, etc.)

#### **Layer 2: Ultimate Entity Extractor** (`ultimate_final_solution_entity_extractor.py`)
- **Method**: Pretrained NER (HiNER/XLM-RoBERTa) + Advanced patterns
- **Speed**: Slower (~200ms)
- **Coverage**: Comprehensive (PERSON, LOCATION, ITEM, DATE, TIME, etc.)

### **How It Works**:

```python
def _extract_entities_comprehensive(self, text: str) -> Dict[str, Any]:
    entities = {}
    
    # Layer 1: Simple extraction (fast)
    simple_entities = self.simple_extractor.extract_entities(text)
    entities.update(simple_entities)
    
    # Layer 2: Ultimate extraction (comprehensive)
    ultimate_entities = self.ultimate_extractor.extract_entities_ultimate_final(text)
    
    # Merge results (ultimate takes priority for conflicts)
    for key, val in ultimate_entities.items():
        if key in entities and isinstance(entities[key], list):
            # Merge lists, remove duplicates
            entities[key] = list(set(entities[key] + val))
        else:
            entities[key] = val
    
    # Add context understanding
    entities["_context_understanding"] = self._get_context_understanding(text)
    
    return entities
```

### **Entity Types Extracted**:
- **Personal**: PERSON, AGE, GENDER, MOBILE_NUMBER, AADHAR, IMEI
- **Location**: CURRENT_ADDRESS, PERMANENT_ADDRESS, INCIDENT_PLACE
- **Family**: FATHER_NAME, MOTHER_NAME, SIBLING_NAMES
- **Incident**: INCIDENT_DATE, INCIDENT_TIME, INCIDENT_TYPE, INCIDENT_DESCRIPTION
- **Culprit**: CULPRIT_DETAILS, NUMBER_OF_CULPRITS
- **Items**: STOLEN_ITEMS, STOLEN_AMOUNT

### **Example**:
- Input: "मेरा नाम राम कुमार है, मैं 26 साल का हूं, मोबाइल 9876543210"
- Extracted:
  - PERSON: ["राम", "कुमार", "राम कुमार"]
  - AGE: ["26"]
  - MOBILE_NUMBER: ["9876543210"]

---

## 3. Context Understanding

### **Method**: Keyword-based scoring system

### **How It Works**:

```python
def _get_context_understanding(self, text: str) -> Dict[str, Any]:
    text_lower = text.lower()
    
    # Define keyword sets for each context
    legal_keywords = ["चोरी", "अपराध", "घटना", "मामला", "FIR", "शिकायत"]
    personal_keywords = ["नाम", "आयु", "मोबाइल", "आधार", "पता"]
    family_keywords = ["पिता", "माता", "भाई", "बहन", "पति", "पत्नी"]
    # ... more keyword sets
    
    # Count matches for each context
    legal_matches = sum(1 for keyword in legal_keywords if keyword in text_lower)
    personal_matches = sum(1 for keyword in personal_keywords if keyword in text_lower)
    # ... more matches
    
    # Calculate scores (normalized 0-1)
    legal_score = min(legal_matches / 3.0, 1.0)
    personal_score = min(personal_matches / 2.0, 1.0)
    # ... more scores
    
    # Determine primary context
    context_scores = {
        "legal_context": legal_score,
        "personal_context": personal_score,
        "family_context": family_score,
        # ... more contexts
    }
    
    primary_context = max(context_scores.items(), key=lambda x: x[1])
    
    return {
        "primary_context": primary_context[0],
        "confidence": primary_context[1],
        "all_scores": context_scores,
        "is_legal": legal_score > 0.1,
        "is_personal": personal_score > 0.1,
        # ... more flags
    }
```

### **Purpose**:
- Determines what the user is talking about (personal info, incident, family, etc.)
- Guides entity-to-field mapping
- Helps prioritize questions

### **Example**:
- Input: "मेरे पिता का नाम सुरेश है"
- Context: `family_context` (confidence: 1.0)
- Action: Map PERSON entity to `father_name` (not `first_name`)

---

## 4. Story Consistency Checking

### **Method**: Dynamic validation based on field type

### **How It Works**:

```python
def _check_story_consistency_and_completeness(self, field_name: str, field_value: str, user_input: str, context: Dict) -> Dict:
    collected_data = self.conversation_state["collected_data"]
    previous_value = collected_data.get(field_name)
    
    result = {
        "is_consistent": True,
        "is_complete": True,
        "completeness_score": 1.0,
        "inconsistency_type": None,
        "confidence": 1.0
    }
    
    # Address consistency check
    if field_name in ["current_address", "permanent_address"]:
        if previous_value and field_value:
            prev_locations = self._extract_location_keywords(previous_value)
            new_locations = self._extract_location_keywords(field_value)
            
            # Check for conflicting locations
            if not set(prev_locations) & set(new_locations) and prev_locations and new_locations:
                result["is_consistent"] = False
                result["inconsistency_type"] = "location_conflict"
        
        # Address completeness check
        completeness_score = self._assess_address_completeness(field_value)
        result["completeness_score"] = completeness_score
        result["is_complete"] = completeness_score >= 0.7
    
    # Numeric field consistency (age, mobile, aadhar)
    elif field_name in ["age", "mobile_number", "aadhar_number"]:
        if previous_value and field_value:
            if str(previous_value) != str(field_value):
                result["is_consistent"] = False
                result["inconsistency_type"] = "value_change"
    
    # Name consistency check
    elif field_name in ["first_name", "father_name", "mother_name"]:
        if previous_value and field_value:
            if previous_value.lower() != field_value.lower():
                result["is_consistent"] = False
                result["inconsistency_type"] = "name_change"
    
    return result
```

### **Purpose**:
- Detects when user contradicts previous information
- Flags incomplete information (e.g., partial addresses)
- Maintains data integrity

### **Example**:
- Previous: `current_address = "दिल्ली"`
- New: `current_address = "मुंबई"`
- Result: `is_consistent = False`, `inconsistency_type = "location_conflict"`
- Action: Constable asks for clarification

---

## 5. Entity-to-Field Mapping

### **Method**: Context-aware dynamic mapping

### **How It Works**:

```python
def _map_entity_to_field_dynamic(self, entity_type: str, entity_value: str, context: Dict, intent_class: int, user_input: str) -> Optional[Tuple[str, str]]:
    collected_data = self.conversation_state["collected_data"]
    conversation_history = self.conversation_state["conversation_history"]
    
    # Get context flags
    is_personal_context = context.get("is_personal_context", False)
    is_family_context = context.get("is_family_context", False)
    is_incident_context = context.get("is_incident", False)
    
    # Detect current conversation phase
    current_phase = self._detect_current_conversation_phase(conversation_history, collected_data)
    
    # Map based on entity type and context
    if entity_type == "PERSON":
        # Check for surname context
        if "उपनाम" in user_input.lower() or "surname" in user_input.lower():
            if not collected_data.get("surname"):
                return ("surname", entity_value)
        
        # Check for family context
        elif is_family_context:
            if "पिता" in user_input.lower() or "father" in user_input.lower():
                if not collected_data.get("father_name"):
                    return ("father_name", entity_value)
            elif "माता" in user_input.lower() or "mother" in user_input.lower():
                if not collected_data.get("mother_name"):
                    return ("mother_name", entity_value)
        
        # Personal context - map to first_name or surname
        elif is_personal_context:
            if not collected_data.get("first_name"):
                return ("first_name", entity_value)
            elif not collected_data.get("surname"):
                return ("surname", entity_value)
    
    elif entity_type == "AGE":
        # Determine whose age based on context
        if "पिता" in user_input.lower():
            return ("father_age", entity_value)
        elif "माता" in user_input.lower():
            return ("mother_age", entity_value)
        elif is_personal_context:
            return ("age", entity_value)
    
    elif entity_type == "LOCATION":
        # Determine address type based on phase and context
        if current_phase == 2:  # Address phase
            if "स्थायी" in user_input.lower() or "permanent" in user_input.lower():
                return ("permanent_address", entity_value)
            elif not collected_data.get("current_address"):
                return ("current_address", entity_value)
        elif is_incident_context:
            return ("incident_place", entity_value)
    
    # ... more mapping logic for other entity types
    
    return None  # No mapping found
```

### **Purpose**:
- Maps extracted entities to specific fields in collected_data
- Uses context to disambiguate (e.g., PERSON → first_name vs father_name)
- Prevents incorrect mappings

### **Example**:
- Entity: `PERSON = "सुरेश"`
- Context: `family_context = True`, user_input contains "पिता"
- Mapping: `("father_name", "सुरेश")`

---

## 6. Conversational AI

### **Two-Tier System**:

#### **Tier 1: Ollama (Primary)**
- **Model**: llama3.1:8b (or best available)
- **Method**: Prompt engineering with context
- **Fallback**: DialogPT if Ollama fails

#### **Tier 2: DialogPT (Fallback)**
- **Model**: GPT2-based dialogue model
- **Method**: Context-based generation
- **Use**: When Ollama is unavailable

### **How It Works**:

```python
def _generate_constable_response_ollama_integrated(self, context: Dict, user_input: str) -> str:
    constable_name = context["constable_persona"]["name"]
    completion_percentage = context["session_data"]["completion_percentage"]
    missing_fields = context["session_data"]["missing_fields"]
    
    # Check for story inconsistencies first
    story_inconsistencies = context.get("story_inconsistencies", [])
    if story_inconsistencies:
        inconsistency = story_inconsistencies[0]
        prompt = f"""
You are {constable_name}, an experienced constable. You have detected a story inconsistency:
- Field: {inconsistency['field']}
- Previous value: {inconsistency['previous_value']}
- New value: {inconsistency['new_value']}

RESPOND AS A REAL CONSTABLE:
1. Point out the inconsistency professionally but firmly
2. Ask for clarification
3. Express concern about accuracy

User just said: "{user_input}"
Respond in Hindi only.
"""
        return self._call_ollama_with_context(prompt)
    
    # Handle missing fields
    elif missing_fields:
        missing_info = missing_fields[0]
        field_context = self._get_field_context_for_question(missing_info)
        
        prompt = f"""
You are {constable_name}, an experienced constable. You need to ask for: {missing_info}

CONTEXT:
- Field: {field_context['field_name']}
- Description: {field_context['description']}
- Example: {field_context['example']}
- Progress: {completion_percentage:.1f}% complete

RESPOND AS A REAL CONSTABLE:
1. Ask for the information naturally
2. Explain why it's needed
3. Be empathetic and professional

User just said: "{user_input}"
Respond in Hindi only.
"""
        return self._call_ollama_with_context(prompt) or self._try_dialogpt_intelligent_fallback(context, user_input)
    
    # All fields collected
    else:
        prompt = f"""You are {constable_name}. All information collected. Ask if user wants formal complaint report prepared."""
        return self._call_ollama_with_context(prompt)
```

### **Ollama Integration**:

```python
def _call_ollama_with_context(self, prompt: str) -> Optional[str]:
    # Build payload with optimized settings
    payload = {
        "model": self.model_name,
        "prompt": prompt,
        "stream": True,
        "options": {
            "temperature": 0.2,  # Lower for more consistent responses
            "top_p": 0.7,
            "num_predict": 200,
            "repeat_penalty": 1.1
        }
    }
    
    # Stream response
    response = requests.post(f"{self.ollama_url}/api/generate", json=payload, stream=True, timeout=45)
    
    # Collect chunks
    full_response = ""
    for line in response.iter_lines():
        if line:
            chunk = json.loads(line)
            if "response" in chunk:
                full_response += chunk["response"]
            if chunk.get("done", False):
                break
    
    # Validate Hindi response
    if self._validate_hindi_response_aggressive(full_response):
        return full_response.strip()
    else:
        return None  # Fallback to DialogPT
```

### **Purpose**:
- Generates natural, empathetic constable responses
- Handles edge cases (inconsistencies, declines, incomplete info)
- Maintains conversation flow

---

## 7. Report Generation

### **Two-Method System**:

#### **Method 1: Ollama Generation (Primary)**
- **Model**: llama3.1:8b
- **Prompt**: Structured 5-paragraph format
- **Length**: 5000-6000 characters (2 pages)
- **Fallback**: Template if Ollama fails

#### **Method 2: Template-Based (Fallback)**
- **Method**: Pre-defined templates with data insertion
- **Format**: 5 paragraphs (merged para_1a-1d into para_1)
- **Length**: ~5000-6000 characters

### **How It Works**:

```python
def _generate_formal_complaint_report_essay(self) -> str:
    collected_data = self.conversation_state["collected_data"]
    
    # Try Ollama first
    ollama_essay = self._generate_essay_with_ollama(collected_data)
    
    if ollama_essay and self._validate_essay_quality(ollama_essay):
        # Validate length (must be 5000+ chars for 2-page PDF)
        if len(ollama_essay.strip()) >= 5000:
            self.conversation_state["generated_essay"] = ollama_essay
            return ollama_essay
        else:
            logger.warning("Ollama essay too short, using template")
    
    # Fallback to template
    template_essay = self._generate_fallback_essay()
    self.conversation_state["generated_essay"] = template_essay
    return template_essay
```

### **Ollama Prompt Structure**:

```python
ollama_prompt = f"""तीसरे व्यक्ति में औपचारिक शिकायत रिपोर्ट लिखें (5000-6000 अक्षर, 2 पेज लंबी, 5 पैराग्राफ):

जानकारी:
{info_section}

फॉर्मेट:
1. DIRECTLY START - तक्रारदार का नाम [नाम] है...
2. EXACTLY 5 पैराग्राफ, प्रत्येक के बीच खाली पंक्ति
3. पैराग्राफ 1: व्यक्तिगत+पता+परिवार+आय (30-35 वाक्य)
4. पैराग्राफ 2: घटना विवरण (15-18 वाक्य)
5. पैराग्राफ 3: अपराधी+वस्तुएं (12-15 वाक्य)
6. पैराग्राफ 4: सारांश (25-30 वाक्य)
7. पैराग्राफ 5: अस्वीकरण (6-8 वाक्य)
8. अंत में बाएं तरफ हस्ताक्षर स्थान

रिपोर्ट लिखें:"""
```

### **Template Structure**:

```python
def _generate_fallback_essay(self) -> str:
    collected_data = self.conversation_state["collected_data"]
    essay_paragraphs = []
    
    # Paragraph 1: Personal + Address + Family + Income (merged)
    para_1a = []  # Personal details
    para_1b = []  # Residence details
    para_1c = []  # Family details
    para_1d = []  # Income details
    
    # Merge into single paragraph 1
    para_1_combined = para_1a + para_1b + para_1c + para_1d
    essay_paragraphs.append(" ".join(para_1_combined))
    
    # Paragraph 2: Incident details
    para_2 = []
    # ... build incident paragraph
    essay_paragraphs.append(" ".join(para_2))
    
    # Paragraph 3: Culprits and items
    para_3 = []
    # ... build culprits paragraph
    essay_paragraphs.append(" ".join(para_3))
    
    # Paragraph 4: Summary
    para_4 = []
    # ... build summary (8-10 sentences)
    essay_paragraphs.append(" ".join(para_4))
    
    # Paragraph 5: Disclaimer
    disclaimer = "मैं यह घोषणा करता/करती हूं..."
    essay_paragraphs.append(disclaimer)
    
    # Join with double newlines
    essay = "\n\n".join(essay_paragraphs)
    
    # Add signature
    essay = self._add_signature_space(essay)
    
    return essay
```

### **Purpose**:
- Generates formal complaint report in Hindi
- Maintains 5-paragraph format
- Ensures 2-page PDF length (5000-6000 chars)

---

## 8. Translation System

### **Model**: NLLB-200 (Facebook)
- **Model**: `facebook/nllb-200-distilled-600M`
- **Method**: Sentence-by-sentence translation
- **Purpose**: Literal translation preserving format

### **How It Works**:

```python
def generate_translation_if_ready(self) -> str:
    generated_essay = self.conversation_state.get("generated_essay")
    
    # Separate signature section
    signature_section = ""
    main_content = generated_essay
    if "हस्ताक्षर:" in generated_essay:
        sig_idx = generated_essay.find("हस्ताक्षर:")
        signature_section = generated_essay[sig_idx:]
        main_content = generated_essay[:sig_idx]
    
    # Split into paragraphs
    paragraphs = main_content.split('\n\n')
    
    # Translate each paragraph sentence-by-sentence
    translated_paragraphs = []
    for paragraph in paragraphs:
        # Split paragraph into sentences
        sentences = re.split(r'([।.!?]\s*)', paragraph)
        sentence_pairs = []
        for j in range(0, len(sentences), 2):
            if j < len(sentences):
                sentence = sentences[j] + (sentences[j+1] if j+1 < len(sentences) else "")
                if sentence.strip():
                    sentence_pairs.append(sentence.strip())
        
        # Translate each sentence individually
        translated_sentences = []
        for sentence in sentence_pairs:
            sent_output = self.translator(
                sentence, 
                src_lang="hin_Deva",  # Hindi
                tgt_lang="mar_Deva"   # Marathi
            )
            translated_sentences.append(sent_output[0]['translation_text'])
        
        # Join translated sentences
        translated_para = " ".join(translated_sentences)
        
        # Preserve literal elements (numbers, dates, names)
        translated_para = self._preserve_literal_elements(paragraph, translated_para)
        
        translated_paragraphs.append(translated_para)
    
    # Join paragraphs
    translated_text = '\n\n'.join(translated_paragraphs)
    
    # Translate signature separately
    if signature_section:
        # ... translate signature
        translated_text += "\n\n" + translated_signature
    
    return translated_text
```

### **Literal Element Preservation**:

```python
def _preserve_literal_elements(self, original: str, translated: str) -> str:
    # Extract numbers, dates, phone numbers, Aadhar, IMEI from original
    all_numbers = re.findall(r'\b\d+[,\d]*\b', original)
    phones = re.findall(r'\b(?:\+91[-.\s]?)?[6-9]\d{9}\b', original)
    aadhars = re.findall(r'\b\d{4}[-.\s]?\d{4}[-.\s]?\d{4}\b', original)
    dates = re.findall(r'(\d{1,2}\s+(?:जनवरी|फरवरी|...)\s+\d{4})', original)
    
    # Restore in translated text
    result = translated
    for phone in phones:
        # Find and replace phone in translation
        result = re.sub(r'\b(?:\+91[-.\s]?)?[6-9]\d{9}\b', phone, result, count=1)
    
    # ... restore other elements
    
    return result
```

### **Purpose**:
- Translates Hindi essay to Marathi
- Preserves literal elements (numbers, dates, names)
- Maintains paragraph structure
- Ensures format consistency

---

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    USER INPUT (Hindi Text)                       │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│  [1] INTENT CLASSIFICATION                                      │
│  ────────────────────────────────                               │
│  Model: DistilBERT (NLU)                                        │
│  Input: User text                                               │
│  Output: Intent class (0-45), Confidence (0-1)                  │
│  Example: "inform_name" (class 12, conf: 0.87)                 │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│  [2] ENTITY EXTRACTION (Two-Layer)                             │
│  ────────────────────────────────                               │
│  Layer 1: Simple Extractor (Regex)                             │
│    → AGE, GENDER, MOBILE_NUMBER, etc.                          │
│  Layer 2: Ultimate Extractor (NER + Patterns)                   │
│    → PERSON, LOCATION, ITEM, DATE, TIME, etc.                  │
│  Output: Dict of entities with values                           │
│  Example: {"PERSON": ["राम"], "AGE": ["26"]}                   │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│  [3] CONTEXT UNDERSTANDING                                      │
│  ────────────────────────────────                               │
│  Method: Keyword-based scoring                                  │
│  Contexts: legal, personal, family, address, employment, etc.   │
│  Output: Primary context, confidence, flags                    │
│  Example: {"primary_context": "personal", "confidence": 1.0}    │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│  [4] STORY CONSISTENCY CHECK                                    │
│  ────────────────────────────────                               │
│  Method: Field-type-specific validation                         │
│  Checks: Value changes, location conflicts, name changes        │
│  Output: is_consistent, is_complete, inconsistency_type        │
│  Example: {"is_consistent": False, "type": "location_conflict"} │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│  [5] ENTITY-TO-FIELD MAPPING                                    │
│  ────────────────────────────────                               │
│  Method: Context-aware dynamic mapping                          │
│  Factors: Context, conversation phase, user input keywords     │
│  Output: (field_name, field_value) tuple                        │
│  Example: ("first_name", "राम")                                │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│  [6] DATA COLLECTION UPDATE                                     │
│  ────────────────────────────────                               │
│  Updates: conversation_state["collected_data"]                   │
│  Tracks: completion_percentage, missing_fields                  │
│  Output: Updated collected_data dict                            │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│  [7] CONVERSATIONAL AI RESPONSE                                 │
│  ────────────────────────────────                               │
│  Primary: Ollama (llama3.1:8b)                                  │
│  Fallback: DialogPT (GPT2-based)                                │
│  Prompt: Context-aware, phase-aware, empathetic                │
│  Output: Hindi response from constable                          │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
                    [If Ready for Essay]
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│  [8] ESSAY GENERATION                                           │
│  ────────────────────────────────                               │
│  Primary: Ollama (structured prompt)                            │
│  Fallback: Template-based (pre-defined format)                  │
│  Format: 5 paragraphs, 5000-6000 chars, 2 pages                  │
│  Output: Hindi formal complaint report                          │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
                    [If Translation Requested]
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│  [9] TRANSLATION (Hindi → Marathi)                              │
│  ────────────────────────────────                               │
│  Model: NLLB-200 (Facebook)                                    │
│  Method: Sentence-by-sentence translation                       │
│  Preservation: Numbers, dates, names, format                    │
│  Output: Marathi formal complaint report                        │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
                    [Response to User]
```

---

## Key Design Decisions

### 1. **Why Two Entity Extractors?**
- **Simple**: Fast, covers basic cases
- **Ultimate**: Comprehensive, handles edge cases
- **Combined**: Best of both worlds

### 2. **Why Context Understanding?**
- Disambiguates entity mappings (e.g., PERSON → first_name vs father_name)
- Guides conversation flow
- Prioritizes questions

### 3. **Why Story Consistency?**
- Maintains data integrity
- Detects user errors/contradictions
- Ensures report accuracy

### 4. **Why Ollama + DialogPT?**
- **Ollama**: Better quality, more natural responses
- **DialogPT**: Reliable fallback when Ollama unavailable
- **Combined**: Always have a response

### 5. **Why Sentence-by-Sentence Translation?**
- Prevents truncation
- Ensures literal accuracy
- Preserves format

---

## Performance Metrics

- **Intent Classification**: ~50ms (DistilBERT)
- **Entity Extraction**: ~200ms (Simple + Ultimate)
- **Context Understanding**: ~10ms (Keyword matching)
- **Ollama Response**: ~2-5s (depends on model)
- **Essay Generation**: ~30-120s (Ollama) or ~100ms (Template)
- **Translation**: ~5-10s (sentence-by-sentence)

---

## Accuracy Targets

- **Extraction Accuracy**: 85%+ (working metric)
- **Mapping Accuracy**: 85%+ (working metric)
- **Essay Accuracy**: 85%+ (working metric)
- **Translation Accuracy**: 85%+ (working metric)
- **Field Collection**: 100% (completion threshold)

---

This architecture ensures a **production-ready, robust, and accurate** system for generating formal complaint reports in Hindi and Marathi.


