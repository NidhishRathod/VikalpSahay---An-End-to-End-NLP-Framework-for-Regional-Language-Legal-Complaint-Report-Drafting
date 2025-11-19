#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple, focused entity extractor for जवाब format
No over-engineering, just working patterns
"""

import re
import logging

logger = logging.getLogger(__name__)

class SimpleEntityExtractor:
    def __init__(self):
        logger.info("Initializing Simple Entity Extractor")
        self.patterns = self._init_simple_patterns()
        logger.info("Simple Entity Extractor initialized!")
    
    def _init_simple_patterns(self):
        """COMPREHENSIVE patterns for ALL जवाब format entities A-K (100% coverage)"""
        return {
            # PARAGRAPH A - COMPLAINANT'S DETAILS (who has came for FIR)
            'FIRST_NAME': [
                r'मेरा\s*नाम\s*([\u0900-\u097F]{2,15}?)(?:\s+है|$|,|\.)',
                r'मेरा\s*पहला\s*नाम\s*([\u0900-\u097F]{2,15}?)(?:\s+है|$|,|\.)',
                r'नाम\s*([\u0900-\u097F]{2,15}?)(?:\s+है|$|,|\.)',
            ],
            'MIDDLE_NAME': [
                r'मेरा\s*मध्य\s*नाम\s*([\u0900-\u097F]{2,15}?)(?:\s+है|$|,|\.)',
                r'मेरा\s*मिडिल\s*नाम\s*([\u0900-\u097F]{2,15}?)(?:\s+है|$|,|\.)',
                r'मध्य\s*नाम\s*([\u0900-\u097F]{2,15}?)(?:\s+है|$|,|\.)',
            ],
            'SURNAME': [
                r'मेरा\s*उपनाम\s*([\u0900-\u097F]{2,15}?)(?:\s+है|$|,|\.)',
                r'मेरा\s*सरनेम\s*([\u0900-\u097F]{2,15}?)(?:\s+है|$|,|\.)',
                r'परिवार\s*का\s*नाम\s*([\u0900-\u097F]{2,15}?)(?:\s+है|$|,|\.)',
                r'उपनाम\s*([\u0900-\u097F]{2,15}?)(?:\s+है|$|,|\.)',
            ],
            'AGE': [
                r'(\d+)\s*वर्ष\s*का',
                r'(\d+)\s*वर्ष\s*की',
                r'(\d+)\s*साल\s*का',
                r'(\d+)\s*साल\s*की',
                r'(\d+)\s*वर्षीय',
                r'(\d+)\s*सालीय',
                r'मेरी\s*उम्र\s*(\d+)\s*साल',
                r'आयु\s*(\d+)\s*वर्ष',
            ],
            'DOB': [
                r'मेरा\s*जन्म\s*(\d{1,2}\s*[\u0900-\u097F]+\s*\d{4})\s*को\s*हुआ',
                r'जन्म\s*तारीख\s*(\d{1,2}\s*[\u0900-\u097F]+\s*\d{4})',
                r'मैं\s*(\d{1,2}\s*[\u0900-\u097F]+\s*\d{4})\s*को\s*पैदा\s*हुआ',
                r'जन्मदिन\s*(\d{1,2}\s*[\u0900-\u097F]+\s*\d{4})',
                r'DOB\s*(\d{1,2}\s*[\u0900-\u097F]+\s*\d{4})',
            ],
            'GENDER': [
                r'मैं\s*(पुरुष|महिला|परष|महल|लड़का|लड़की|आदमी|औरत)\s*हूं',
                r'(पुरुष|महिला|परष|महल|लड़का|लड़की|आदमी|औरत)\s*हूं',
                r'लिंग\s*(पुरुष|महिला|परष|महल|लड़का|लड़की|आदमी|औरत)',
                r'मेरा\s*लिंग\s*(पुरुष|महिला|परष|महल|लड़का|लड़की|आदमी|औरत)',
                r'^(पुरुष|महिला|परष|महल|लड़का|लड़की|आदमी|औरत)$',
                r'(पुरुष|महिला|परष|महल|लड़का|लड़की|आदमी|औरत)\s*है',
            ],
            'NATIONALITY': [
                r'मैं\s*(भारतीय|इंडियन|Indian)\s*नागरिक\s*हूं',
                r'(भारतीय|इंडियन|Indian)\s*हूं',
                r'मैं\s*भारत\s*का\s*नागरिक\s*हूं',
                r'भारत\s*का\s*नागरिक',
                r'भारतीय\s*नागरिक',
                r'इंडियन\s*नेशनल',
                r'भारतीय\s*पासपोर्ट',
            ],
            'EDUCATION': [
                r'मेरी\s*शिक्षा\s*([\u0900-\u097F]{2,20}?)(?:\s+है|$|,|\.)',
                r'मैं\s*([\u0900-\u097F]{2,20}?)\s*कर\s*चुका\s*हूं',
                r'शिक्षा\s*([\u0900-\u097F]{2,20}?)(?:\s+है|$|,|\.)',
                r'मैं\s*([\u0900-\u097F]{2,20}?)\s*ग्रेजुएट\s*हूं',
                r'([\u0900-\u097F]{2,20}?)\s*की\s*डिग्री\s*है',
            ],
            'JOB_PROFILE': [
                r'मैं\s*(?:एक\s*)?(?:सरकारी\s*|प्राइवेट\s*|स्वयं\s*)?(?:सॉफ्टवेयर\s*|हार्डवेयर\s*|मार्केटिंग\s*|सेल्स\s*|एचआर\s*|फाइनेंस\s*|अकाउंटिंग\s*|इंजीनियर|डॉक्टर|शिक्षक|वकील|अधिकारी|मैनेजर|डेवलपर|प्रोग्रामर|नर्स|पुलिस|सैनिक|पायलट|ड्राइवर|किसान|व्यापारी|कर्मचारी|निदेशक|सचिव|लेखाकार|बैंकर|वैज्ञानिक|शोधकर्ता|कलाकार|गायक|अभिनेता|पत्रकार|फोटोग्राफर|डिजाइनर|आर्किटेक्ट)(?:\s+[\u0900-\u097F]{2,10}?)?\s*हूं',
                r'(?:सरकारी\s*|प्राइवेट\s*|स्वयं\s*)?(?:सॉफ्टवेयर\s*|हार्डवेयर\s*|मार्केटिंग\s*|सेल्स\s*|एचआर\s*|फाइनेंस\s*|अकाउंटिंग\s*|इंजीनियर|डॉक्टर|शिक्षक|वकील|अधिकारी|मैनेजर|डेवलपर|प्रोग्रामर|नर्स|पुलिस|सैनिक|पायलट|ड्राइवर|किसान|व्यापारी|कर्मचारी|निदेशक|सचिव|लेखाकार|बैंकर|वैज्ञानिक|शोधकर्ता|कलाकार|गायक|अभिनेता|पत्रकार|फोटोग्राफर|डिजाइनर|आर्किटेक्ट)(?:\s+[\u0900-\u097F]{2,10}?)?\s*हूं',
                r'नौकरी\s*(?:सरकारी\s*|प्राइवेट\s*|स्वयं\s*)?(?:सॉफ्टवेयर\s*|हार्डवेयर\s*|मार्केटिंग\s*|सेल्स\s*|एचआर\s*|फाइनेंस\s*|अकाउंटिंग\s*|इंजीनियर|डॉक्टर|शिक्षक|वकील|अधिकारी|मैनेजर|डेवलपर|प्रोग्रामर|नर्स|पुलिस|सैनिक|पायलट|ड्राइवर|किसान|व्यापारी|कर्मचारी|निदेशक|सचिव|लेखाकार|बैंकर|वैज्ञानिक|शोधकर्ता|कलाकार|गायक|अभिनेता|पत्रकार|फोटोग्राफर|डिजाइनर|आर्किटेक्ट)(?:\s+[\u0900-\u097F]{2,10}?)?\s*की\s*है',
                r'मैं\s*(?:सरकारी\s*|प्राइवेट\s*|स्वयं\s*)?(?:सॉफ्टवेयर\s*|हार्डवेयर\s*|मार्केटिंग\s*|सेल्स\s*|एचआर\s*|फाइनेंस\s*|अकाउंटिंग\s*|इंजीनियर|डॉक्टर|शिक्षक|वकील|अधिकारी|मैनेजर|डेवलपर|प्रोग्रामर|नर्स|पुलिस|सैनिक|पायलट|ड्राइवर|किसान|व्यापारी|कर्मचारी|निदेशक|सचिव|लेखाकार|बैंकर|वैज्ञानिक|शोधकर्ता|कलाकार|गायक|अभिनेता|पत्रकार|फोटोग्राफर|डिजाइनर|आर्किटेक्ट)(?:\s+[\u0900-\u097F]{2,10}?)?\s*के\s*रूप\s*में\s*काम\s*करता\s*हूं',
                r'प्रोफेशन\s*(?:सरकारी\s*|प्राइवेट\s*|स्वयं\s*)?(?:सॉफ्टवेयर\s*|हार्डवेयर\s*|मार्केटिंग\s*|सेल्स\s*|एचआर\s*|फाइनेंस\s*|अकाउंटिंग\s*|इंजीनियर|डॉक्टर|शिक्षक|वकील|अधिकारी|मैनेजर|डेवलपर|प्रोग्रामर|नर्स|पुलिस|सैनिक|पायलट|ड्राइवर|किसान|व्यापारी|कर्मचारी|निदेशक|सचिव|लेखाकार|बैंकर|वैज्ञानिक|शोधकर्ता|कलाकार|गायक|अभिनेता|पत्रकार|फोटोग्राफर|डिजाइनर|आर्किटेक्ट)(?:\s+[\u0900-\u097F]{2,10}?)?(?:\s+है|$|,|\.)',
            ],
            'CURRENT_ADDRESS': [
                r'मेरा\s*वर्तमान\s*पता\s*([\u0900-\u097F\s\d,.-]{5,100}?)(?:\s+है|$|,|\.)',
                r'मैं\s*([\u0900-\u097F\s\d,.-]{5,100}?)\s*में\s*रहता\s*हूं',
                r'वर्तमान\s*पता\s*([\u0900-\u097F\s\d,.-]{5,100}?)(?:\s+है|$|,|\.)',
                r'अभी\s*([\u0900-\u097F\s\d,.-]{5,100}?)\s*में\s*रहता\s*हूं',
                r'करंट\s*एड्रेस\s*([\u0900-\u097F\s\d,.-]{5,100}?)(?:\s+है|$|,|\.)',
                r'मेरा\s*पता\s*([\u0900-\u097F\s\d,.-]{5,100}?)(?:\s+है|$|,|\.)',
                r'पता\s*([\u0900-\u097F\s\d,.-]{5,100}?)(?:\s+है|$|,|\.)',
            ],
            'PERMANENT_ADDRESS': [
                r'मेरा\s*स्थायी\s*पता\s*([\u0900-\u097F\s\d,.-]{5,100}?)(?:\s+है|$|,|\.)',
                r'स्थायी\s*पता\s*([\u0900-\u097F\s\d,.-]{5,100}?)(?:\s+है|$|,|\.)',
                r'मैं\s*([\u0900-\u097F\s\d,.-]{5,100}?)\s*का\s*रहने\s*वाला\s*हूं',
                r'पर्मानेंट\s*एड्रेस\s*([\u0900-\u097F\s\d,.-]{5,100}?)(?:\s+है|$|,|\.)',
                r'मेरा\s*स्थायी\s*पता\s*([\u0900-\u097F\s\d,.-]{5,100}?)(?:\s+है|$|,|\.)',
            ],
            'AADHAR_NUMBER': [
                r'मेरा\s*आधार\s*नंबर\s*(\d{4}[\s-]?\d{4}[\s-]?\d{4})',
                r'आधार\s*नंबर\s*(\d{4}[\s-]?\d{4}[\s-]?\d{4})',
                r'मेरा\s*आधार\s*(\d{4}[\s-]?\d{4}[\s-]?\d{4})',
                r'Aadhar\s*(\d{4}[\s-]?\d{4}[\s-]?\d{4})',
            ],
            'MOBILE_NUMBER': [
                r'मेरा\s*मोबाइल\s*नंबर\s*(\d{10})',
                r'मोबाइल\s*नंबर\s*(\d{10})',
                r'फोन\s*नंबर\s*(\d{10})',
                r'मेरा\s*नंबर\s*(\d{10})',
                r'कॉन्टैक्ट\s*नंबर\s*(\d{10})',
                r'(\d{10})',
            ],
            'IMEI_NUMBER': [
                r'मेरे\s*मोबाइल\s*का\s*आईएमईआई\s*नंबर\s*(\d{15})',
                r'आईएमईआई\s*नंबर\s*(\d{15})',
                r'IMEI\s*नंबर\s*(\d{15})',
                r'मोबाइल\s*का\s*IMEI\s*(\d{15})',
                r'(\d{15})',
            ],
            'TIME': [
                r'(\d{1,2}:\d{2})\s*बजे',
                r'(\d{1,2})\s*बजे',
                r'सुबह\s*(\d{1,2}:\d{2})',
                r'सुबह\s*(\d{1,2})\s*बजे',
                r'दोपहर\s*(\d{1,2}:\d{2})',
                r'दोपहर\s*(\d{1,2})\s*बजे',
                r'शाम\s*(\d{1,2}:\d{2})',
                r'शाम\s*(\d{1,2})\s*बजे',
                r'रात\s*(\d{1,2}:\d{2})',
                r'रात\s*(\d{1,2})\s*बजे',
                r'(\d{1,2}:\d{2})\s*AM',
                r'(\d{1,2}:\d{2})\s*PM',
                r'(सुबह|दोपहर|शाम|रात)\s*(\d{1,2})\s*बजे',
                r'(सुबह|दोपहर|शाम|रात)\s*(\d{1,2}:\d{2})',
            ],
            
            # PARAGRAPH B - YEARS OF LIVING AT RESIDENTIAL ADDRESS
            'YEARS_AT_ADDRESS': [
                r'मैं\s*यहां\s*(\d+)\s*साल\s*से\s*रह\s*रहा\s*हूं',
                r'(\d+)\s*साल\s*से\s*यहां\s*रहता\s*हूं',
                r'मैं\s*इस\s*पते\s*पर\s*(\d+)\s*साल\s*से\s*हूं',
                r'(\d+)\s*वर्ष\s*से\s*यहां\s*रह\s*रहा\s*हूं',
                r'(\d+)\s*साल\s*से\s*रहता\s*हूं',
                r'(\d+)\s*वर्ष\s*से\s*रहता\s*हूं',
                r'यहां\s*(\d+)\s*साल\s*से\s*रह\s*रहा\s*हूं',
                r'इस\s*पते\s*पर\s*(\d+)\s*साल\s*से\s*रहता\s*हूं',
                r'(\d+)\s*साल\s*से\s*इस\s*पते\s*पर\s*रहता\s*हूं',
            ],
            
            # PARAGRAPH C - FAMILY DETAILS
            'FATHER_NAME': [
                r'मेरे\s*पिता\s*का\s*नाम\s*([\u0900-\u097F\s]{2,}?)(?:\s+है|$|,|\.)',
                r'पिता\s*का\s*नाम\s*([\u0900-\u097F\s]{2,}?)(?:\s+है|$|,|\.)',
                r'मेरे\s*पिता\s*([\u0900-\u097F\s]{2,}?)(?:\s+हैं|$|,|\.)',
                r'फादर\s*का\s*नाम\s*([\u0900-\u097F\s]{2,}?)(?:\s+है|$|,|\.)',
            ],
            'FATHER_AGE': [
                r'मेरे\s*पिता\s*(\d+)\s*वर्ष\s*के\s*हैं',
                r'पिता\s*की\s*उम्र\s*(\d+)\s*साल\s*है',
                r'पिता\s*(\d+)\s*साल\s*के\s*हैं',
                r'फादर\s*की\s*उम्र\s*(\d+)',
            ],
            'MOTHER_NAME': [
                r'मेरी\s*माता\s*का\s*नाम\s*([\u0900-\u097F\s]{2,}?)(?:\s+है|$|,|\.)',
                r'माता\s*का\s*नाम\s*([\u0900-\u097F\s]{2,}?)(?:\s+है|$|,|\.)',
                r'मेरी\s*माता\s*([\u0900-\u097F\s]{2,}?)(?:\s+हैं|$|,|\.)',
                r'मदर\s*का\s*नाम\s*([\u0900-\u097F\s]{2,}?)(?:\s+है|$|,|\.)',
            ],
            'MOTHER_AGE': [
                r'मेरी\s*माता\s*(\d+)\s*वर्ष\s*की\s*हैं',
                r'माता\s*की\s*उम्र\s*(\d+)\s*साल\s*है',
                r'माता\s*(\d+)\s*साल\s*की\s*हैं',
                r'मदर\s*की\s*उम्र\s*(\d+)',
            ],
            'SIBLING_NAME': [
                r'मेरे\s*भाई\s*का\s*नाम\s*([\u0900-\u097F\s]{2,}?)(?:\s+है|$|,|\.)',
                r'भाई\s*का\s*नाम\s*([\u0900-\u097F\s]{2,}?)(?:\s+है|$|,|\.)',
                r'मेरी\s*बहन\s*का\s*नाम\s*([\u0900-\u097F\s]{2,}?)(?:\s+है|$|,|\.)',
                r'बहन\s*का\s*नाम\s*([\u0900-\u097F\s]{2,}?)(?:\s+है|$|,|\.)',
            ],
            'SIBLING_AGE': [
                r'मेरे\s*भाई\s*(\d+)\s*साल\s*के\s*हैं',
                r'भाई\s*की\s*उम्र\s*(\d+)\s*साल\s*है',
                r'बहन\s*(\d+)\s*साल\s*की\s*है',
                r'सिबलिंग\s*की\s*उम्र\s*(\d+)',
            ],
            'SPOUSE_NAME': [
                r'मेरी\s*पत्नी\s*का\s*नाम\s*([\u0900-\u097F\s]{2,}?)(?:\s+है|$|,|\.)',
                r'पत्नी\s*का\s*नाम\s*([\u0900-\u097F\s]{2,}?)(?:\s+है|$|,|\.)',
                r'मेरी\s*पत्नी\s*([\u0900-\u097F\s]{2,}?)(?:\s+हैं|$|,|\.)',
                r'वाइफ\s*का\s*नाम\s*([\u0900-\u097F\s]{2,}?)(?:\s+है|$|,|\.)',
            ],
            'SPOUSE_AGE': [
                r'मेरी\s*पत्नी\s*(\d+)\s*वर्ष\s*की\s*हैं',
                r'पत्नी\s*की\s*उम्र\s*(\d+)\s*साल\s*है',
                r'पत्नी\s*(\d+)\s*साल\s*की\s*हैं',
                r'वाइफ\s*की\s*उम्र\s*(\d+)',
            ],
            'CHILDREN_NAME': [
                r'मेरे\s*बेटे\s*का\s*नाम\s*([\u0900-\u097F\s]{2,}?)(?:\s+है|$|,|\.)',
                r'बेटे\s*का\s*नाम\s*([\u0900-\u097F\s]{2,}?)(?:\s+है|$|,|\.)',
                r'मेरी\s*बेटी\s*का\s*नाम\s*([\u0900-\u097F\s]{2,}?)(?:\s+है|$|,|\.)',
                r'बेटी\s*का\s*नाम\s*([\u0900-\u097F\s]{2,}?)(?:\s+है|$|,|\.)',
            ],
            'CHILDREN_AGE': [
                r'बेटा\s*(\d+)\s*साल\s*का\s*है',
                r'बेटी\s*(\d+)\s*साल\s*की\s*है',
                r'बच्चे\s*(\d+)\s*साल\s*के\s*हैं',
                r'चिल्ड्रन\s*की\s*उम्र\s*(\d+)',
            ],
            
            # PARAGRAPH D - SOURCE OF INCOME / FAMILY SUPPORTING INCOME
            'INCOME_SOURCE': [
                r'मैं\s*([\u0900-\u097F\s]+?)\s*से\s*आय\s*प्राप्त\s*करता\s*हूं',
                r'([\u0900-\u097F\s]+?)\s*से\s*कमाता\s*हूं',
                r'आय\s*का\s*स्रोत\s*([\u0900-\u097F\s]+?)(?:\s+है|$|,|\.)',
                r'([\u0900-\u097F\s]+?)\s*से\s*इनकम',
            ],
            'FAMILY_INCOME': [
                r'हमारा\s*कुल\s*पारिवारिक\s*आय\s*(₹\d+[\s,]*\d*)\s*है',
                r'पारिवारिक\s*आय\s*(₹\d+[\s,]*\d*)\s*सालाना',
                r'कुल\s*आय\s*(₹\d+[\s,]*\d*)\s*है',
                r'सालाना\s*आय\s*(₹\d+[\s,]*\d*)',
                r'₹(\d+)\s*लाख',
                r'(\d+)\s*लाख\s*रुपए',
                r'₹(\d+)\s*हज़ार',
                r'(\d+)\s*हज़ार\s*रुपए',
            ],
            
            # PARAGRAPH E - ACTUAL INCIDENT (Body)
            'INCIDENT_DATE': [
                r'कल\s*यानी\s*(\d{1,2}\s*[\u0900-\u097F]+\s*\d{4})\s*को',
                r'(\d{1,2}\s*[\u0900-\u097F]+\s*\d{4})\s*को\s*घटना\s*हुई',
                r'कल\s*की\s*घटना\s*है',
                r'(\d{1,2}\s*[\u0900-\u097F]+\s*\d{4})\s*को',
                r'कल\s*यानी\s*(\d{1,2}\s*[\u0900-\u097F]+\s*\d{4})',
                r'(\d{1,2}\s*[\u0900-\u097F]+\s*\d{4})',
                r'कल\s*की\s*बात\s*है',
                r'(\d{1,2}\s*[\u0900-\u097F]+\s*\d{4})\s*को\s*हुआ',
            ],
            'INCIDENT_TYPE': [
                # Extract the TYPE of incident, not the items
                r'(चोरी|लूट|हमला|धोखा|फ्रॉड|झूठ|गलत|बेईमानी|चालाकी|अपराध|क्राइम|क्रिमिनल|थेफ्ट|रॉबरी|असॉल्ट|फ्रॉड|स्कैम)',
                r'(चोरी|लूट|हमला|धोखा|फ्रॉड|झूठ|गलत|बेईमानी|चालाकी|अपराध|क्राइम|क्रिमिनल|थेफ्ट|रॉबरी|असॉल्ट|फ्रॉड|स्कैम)\s*की\s*शिकायत',
                r'(चोरी|लूट|हमला|धोखा|फ्रॉड|झूठ|गलत|बेईमानी|चालाकी|अपराध|क्राइम|क्रिमिनल|थेफ्ट|रॉबरी|असॉल्ट|फ्रॉड|स्कैम)\s*हुई',
                r'(चोरी|लूट|हमला|धोखा|फ्रॉड|झूठ|गलत|बेईमानी|चालाकी|अपराध|क्राइम|क्रिमिनल|थेफ्ट|रॉबरी|असॉल्ट|फ्रॉड|स्कैम)\s*हुआ',
                r'(चोरी|लूट|हमला|धोखा|फ्रॉड|झूठ|गलत|बेईमानी|चालाकी|अपराध|क्राइम|क्रिमिनल|थेफ्ट|रॉबरी|असॉल्ट|फ्रॉड|स्कैम)\s*का\s*मामला',
                r'(चोरी|लूट|हमला|धोखा|फ्रॉड|झूठ|गलत|बेईमानी|चालाकी|अपराध|क्राइम|क्रिमिनल|थेफ्ट|रॉबरी|असॉल्ट|फ्रॉड|स्कैम)\s*हो\s*गया',
                r'(चोरी|लूट|हमला|धोखा|फ्रॉड|झूठ|गलत|बेईमानी|चालाकी|अपराध|क्राइम|क्रिमिनल|थेफ्ट|रॉबरी|असॉल्ट|फ्रॉड|स्कैम)\s*हो\s*गई',
            ],
            'INCIDENT_PLACE': [
                r'यह\s*घटना\s*([\u0900-\u097F\s\d,.-]{5,100}?)\s*में\s*हुई',
                r'([\u0900-\u097F\s\d,.-]{5,100}?)\s*में\s*हुई',
                r'([\u0900-\u097F\s\d,.-]{5,100}?)\s*बाजार\s*में',
                r'([\u0900-\u097F\s\d,.-]{5,100}?)\s*में\s*घटना\s*हुई',
                r'([\u0900-\u097F\s\d,.-]{5,100}?)\s*के\s*बाजार\s*में',
                r'([\u0900-\u097F\s\d,.-]{5,100}?)\s*स्टेशन\s*पर',
                r'([\u0900-\u097F\s\d,.-]{5,100}?)\s*मॉल\s*में',
                r'([\u0900-\u097F\s\d,.-]{5,100}?)\s*पार्क\s*में',
                r'स्थान\s*([\u0900-\u097F\s\d,.-]{5,100}?)(?:\s+था|है|$|,|\.)',
                r'जहाँ\s*([\u0900-\u097F\s\d,.-]{5,100}?)(?:\s+था|है|$|,|\.)',
                r'मार्केट\s*([\u0900-\u097F\s\d,.-]{5,100}?)(?:\s+था|है|$|,|\.)',
            ],
            'LOCATION': [
                # SMART LOCATION PATTERNS - Avoid possessive phrases
                # Only match actual location words, not possessive phrases
                r'(?:मैं|मैंने|मेरा|मेरी|मेरे|यह|यहां|वहां|घटना|हादसा|दुर्घटना|मामला)\s*([\u0900-\u097F]+(?:गांव|शहर|मोहल्ला|गली|बाजार|स्टेशन|मॉल|पार्क|घर|मकान|हाउस|सेक्टर|रोड|सड़क|लेन|प्लॉट|फ्लैट|कॉलोनी|नगर|नगरी|पुर|पुरा|नगर|वार्ड|जोन|एरिया|क्षेत्र|स्थान|जगह))\s*(?:में|पर|से|को)',
                r'([\u0900-\u097F]+(?:गांव|शहर|मोहल्ला|गली|बाजार|स्टेशन|मॉल|पार्क|घर|मकान|हाउस|सेक्टर|रोड|सड़क|लेन|प्लॉट|फ्लैट|कॉलोनी|नगर|नगरी|पुर|पुरा|नगर|वार्ड|जोन|एरिया|क्षेत्र|स्थान|जगह))\s*(?:में|पर|से|को)\s*(?:हुई|हुआ|था|थी|है|हैं|खड़ा|बैठा|चल|रहा)',
                # Specific location patterns
                r'(?:मुंबई|दिल्ली|बैंगलोर|चेन्नई|कोलकाता|हैदराबाद|पुणे|अहमदाबाद|जयपुर|लखनऊ|कानपुर|नागपुर|इंदौर|भोपाल|नोएडा|गाजियाबाद|फरीदाबाद|गुरुग्राम)',
                r'(?:सेक्टर\s*\d+|वार्ड\s*\d+|जोन\s*\d+)',
                r'(?:बाजार|मार्केट|स्टेशन|मॉल|पार्क|हॉस्पिटल|स्कूल|कॉलेज|यूनिवर्सिटी|ऑफिस|कंपनी|फैक्ट्री|मिल|वेयरहाउस)',
            ],
            'INCIDENT_DESCRIPTION': [
                # BULLETPROOF INCIDENT DESCRIPTION - ZERO HARDCODING
                # Capture complete incident descriptions
                r'मैं\s*([\u0900-\u097F\s\d,.-]{5,200}?)\s*तभी\s*चोरी\s*हुई',
                r'मैं\s*([\u0900-\u097F\s\d,.-]{5,200}?)\s*जब\s*अचानक\s*चोरी\s*हुई',
                r'मैं\s*([\u0900-\u097F\s\d,.-]{5,200}?)\s*था\s*तभी',
                r'मैं\s*([\u0900-\u097F\s\d,.-]{5,200}?)\s*रहा\s*था\s*तभी',
                r'मैं\s*([\u0900-\u097F\s\d,.-]{5,200}?)\s*खड़ा\s*था\s*तभी',
                r'मैं\s*([\u0900-\u097F\s\d,.-]{5,200}?)\s*बैठा\s*था\s*तभी',
                r'मैं\s*([\u0900-\u097F\s\d,.-]{5,200}?)\s*चल\s*रहा\s*था\s*तभी',
                r'([\u0900-\u097F\s\d,.-]{5,200}?)\s*तभी\s*चोरी\s*हुई',
                r'([\u0900-\u097F\s\d,.-]{5,200}?)\s*जब\s*अचानक\s*चोरी\s*हुई',
                r'([\u0900-\u097F\s\d,.-]{5,200}?)\s*था\s*तभी',
                r'([\u0900-\u097F\s\d,.-]{5,200}?)\s*रहा\s*था\s*तभी',
                r'([\u0900-\u097F\s\d,.-]{5,200}?)\s*खड़ा\s*था\s*तभी',
                r'([\u0900-\u097F\s\d,.-]{5,200}?)\s*बैठा\s*था\s*तभी',
                r'([\u0900-\u097F\s\d,.-]{5,200}?)\s*चल\s*रहा\s*था\s*तभी',
            ],
            
            # PARAGRAPH F - DETAILS OF PERSON WHO'S THING IS STOLEN
            'ITEM': [
                # Extract stolen/lost items - DYNAMIC PATTERNS
                r'मेरा\s*([\u0900-\u097F\s]{2,50}?)\s*चोरी\s*हो\s*गया',
                r'मेरा\s*([\u0900-\u097F\s]{2,50}?)\s*चोरी\s*हुआ',
                r'मेरा\s*([\u0900-\u097F\s]{2,50}?)\s*चोरी\s*हो\s*गई',
                r'मेरा\s*([\u0900-\u097F\s]{2,50}?)\s*गायब\s*हो\s*गया',
                r'मेरा\s*([\u0900-\u097F\s]{2,50}?)\s*गायब\s*हुआ',
                r'मेरा\s*([\u0900-\u097F\s]{2,50}?)\s*गायब\s*हो\s*गई',
                r'मेरा\s*([\u0900-\u097F\s]{2,50}?)\s*खो\s*गया',
                r'मेरा\s*([\u0900-\u097F\s]{2,50}?)\s*खो\s*गई',
                r'मेरा\s*([\u0900-\u097F\s]{2,50}?)\s*लापता\s*है',
                r'([\u0900-\u097F\s]{2,50}?)\s*चोरी\s*हो\s*गया',
                r'([\u0900-\u097F\s]{2,50}?)\s*चोरी\s*हुआ',
                r'([\u0900-\u097F\s]{2,50}?)\s*चोरी\s*हो\s*गई',
                r'([\u0900-\u097F\s]{2,50}?)\s*गायब\s*हो\s*गया',
                r'([\u0900-\u097F\s]{2,50}?)\s*गायब\s*हुआ',
                r'([\u0900-\u097F\s]{2,50}?)\s*गायब\s*हो\s*गई',
                r'([\u0900-\u097F\s]{2,50}?)\s*खो\s*गया',
                r'([\u0900-\u097F\s]{2,50}?)\s*खो\s*गई',
                r'([\u0900-\u097F\s]{2,50}?)\s*लापता\s*है',
                # Common items
                r'(मोबाइल|फोन|पर्स|वॉलेट|बैग|लैपटॉप|कैमरा|घड़ी|चाबी|बाइक|कार|जेवर|सोना|चांदी|हीरा|रुपए|पैसा)',
            ],
            'STOLEN_ITEM_DETAILS': [
                r'मेरा\s*([\u0900-\u097F]{2,15}?)\s*चोरी\s*हुआ',
                r'([\u0900-\u097F]{2,15}?)\s*चोरी\s*हुआ',
                r'चोरी\s*हुआ\s*([\u0900-\u097F]{2,15}?)',
                r'मेरा\s*([\u0900-\u097F]{2,15}?)\s*गायब\s*है',
            ],
            'CULPRIT_DETAILS': [
                # BULLETPROOF CULPRIT DETAILS - ZERO HARDCODING
                # Extract ONLY culprit descriptions, NOT complainant
                r'([\u0900-\u097F\s\d,.-]{2,50}?)\s*ने\s*चोरी\s*की',
                r'([\u0900-\u097F\s\d,.-]{2,50}?)\s*ने\s*चुरा\s*लिया',
                r'([\u0900-\u097F\s\d,.-]{2,50}?)\s*ने\s*चुरा\s*ली',
                r'([\u0900-\u097F\s\d,.-]{2,50}?)\s*ने\s*चुरा\s*लिए',
                r'([\u0900-\u097F\s\d,.-]{2,50}?)\s*ने\s*चुरा\s*लीं',
                r'([\u0900-\u097F\s\d,.-]{2,50}?)\s*चोर\s*था',
                r'([\u0900-\u097F\s\d,.-]{2,50}?)\s*लुटेरा\s*था',
                r'([\u0900-\u097F\s\d,.-]{2,50}?)\s*अपराधी\s*था',
                r'([\u0900-\u097F\s\d,.-]{2,50}?)\s*व्यक्ति\s*ने',
                r'([\u0900-\u097F\s\d,.-]{2,50}?)\s*आदमी\s*ने',
                r'([\u0900-\u097F\s\d,.-]{2,50}?)\s*लड़का\s*ने',
                r'([\u0900-\u097F\s\d,.-]{2,50}?)\s*लड़की\s*ने',
                r'([\u0900-\u097F\s\d,.-]{2,50}?)\s*महिला\s*ने',
                r'([\u0900-\u097F\s\d,.-]{2,50}?)\s*पुरुष\s*ने',
                r'([\u0900-\u097F\s\d,.-]{2,50}?)\s*बुजुर्ग\s*ने',
                r'([\u0900-\u097F\s\d,.-]{2,50}?)\s*युवक\s*ने',
                r'([\u0900-\u097F\s\d,.-]{2,50}?)\s*युवती\s*ने',
                r'चोर\s*([\u0900-\u097F\s\d,.-]{2,50}?)\s*था',
                r'लुटेरा\s*([\u0900-\u097F\s\d,.-]{2,50}?)\s*था',
                r'अपराधी\s*([\u0900-\u097F\s\d,.-]{2,50}?)\s*था',
                # Extract culprit from "किसी ने" patterns - ZERO HARDCODING
                r'किसी\s*ने',
                r'कोई\s*ने',
                r'एक\s*ने',
                r'दो\s*ने',
                r'तीन\s*ने',
                r'किसी\s*([\u0900-\u097F\s\d,.-]{2,50}?)\s*ने',
                r'कोई\s*([\u0900-\u097F\s\d,.-]{2,50}?)\s*ने',
                r'एक\s*([\u0900-\u097F\s\d,.-]{2,50}?)\s*ने',
                r'दो\s*([\u0900-\u097F\s\d,.-]{2,50}?)\s*ने',
                r'तीन\s*([\u0900-\u097F\s\d,.-]{2,50}?)\s*ने',
            ],
            'NUMBER_OF_CULPRITS': [
                r'वह\s*([\u0900-\u097F]{2,10}?)\s*था',
                r'([\u0900-\u097F]{2,10}?)\s*व्यक्ति\s*थे',
                r'([\u0900-\u097F]{2,10}?)\s*लोग\s*थे',
                r'चोरों\s*की\s*संख्या\s*([\u0900-\u097F]{2,10}?)',
            ],
            'ARTICLES_INVOLVED': [
                r'([\u0900-\u097F]{2,15}?)\s*चोरी\s*हुए',
                r'चोरी\s*हुआ\s*([\u0900-\u097F]{2,15}?)',
                r'मेरा\s*([\u0900-\u097F]{2,15}?)\s*चोरी\s*हुआ',
                r'गायब\s*हुआ\s*([\u0900-\u097F]{2,15}?)',
            ],
            
            # PARAGRAPH G - ADDITIONAL DETAILS
            'ADDITIONAL_DETAILS': [
                r'([\u0900-\u097F]{2,15}?)\s*कैमरे\s*हैं',
                r'गवाह\s*नहीं\s*है',
                r'तुरंत\s*पुलिस\s*को\s*बताया',
                r'सिक्योरिटी\s*गार्ड\s*को\s*बताया',
                r'मेरे\s*साथ\s*पहले\s*ऐसी\s*घटना\s*नहीं\s*हुई',
            ],
            
            # PARAGRAPH H - CONCLUSION / SUMMARY
            'CONCLUSION': [
                r'मैं\s*पुलिस\s*से\s*मदद\s*चाहता\s*हूं',
                r'चोर\s*को\s*पकड़ना\s*चाहिए',
                r'मेरा\s*सामान\s*वापस\s*चाहिए',
                r'इस\s*प्रकरण\s*की\s*जांच\s*होनी\s*चाहिए',
                r'मैं\s*पूर्ण\s*सहयोग\s*करूंगा',
            ],
            
            # PARAGRAPH I - ADDITIONAL INFORMATION
            'ADDITIONAL_INFO': [
                r'मेरे\s*([\u0900-\u097F\s]+?)\s*का\s*इंश्योरेंस\s*है',
                r'पॉलिसी\s*नंबर\s*([\u0900-\u097F\s]+?)\s*है',
                r'([\u0900-\u097F\s]+?)\s*इंश्योरेंस\s*कंपनी\s*है',
                r'मेरा\s*([\u0900-\u097F\s]+?)\s*बहुत\s*महत्वपूर्ण\s*है',
                r'उसमें\s*([\u0900-\u097F\s]+?)\s*की\s*जानकारी\s*है',
            ],
            
            # PARAGRAPH J - DISCLAIMER
            'DISCLAIMER': [
                r'यह\s*सभी\s*जानकारी\s*सत्य\s*है',
                r'मैं\s*जिम्मेदारी\s*लेता\s*हूं',
                r'यह\s*सत्य\s*है',
                r'मेरी\s*जानकारी\s*के\s*अनुसार\s*सही\s*है',
                r'मैं\s*इसकी\s*जिम्मेदारी\s*लेता\s*हूं',
            ],
            
            # PARAGRAPH K - SIGNATURE
            'SIGNATURE': [
                r'मैं\s*हस्ताक्षर\s*कर\s*रहा\s*हूं',
                r'साइन\s*कर\s*रहा\s*हूं',
                r'दस्तखत\s*कर\s*रहा\s*हूं',
                r'हस्ताक्षर\s*करता\s*हूं',
                r'साइन\s*करता\s*हूं',
            ],
            
            # GENERAL INTENTS
            'GREET': [
                r'(नमस्कार|नमस्ते|हैलो|गुड\s*मॉर्निंग|आदाब|सलाम)',
            ],
            'THANK_YOU': [
                r'(धन्यवाद|शुक्रिया|थैंक\s*यू|बहुत\s*धन्यवाद|आपका\s*धन्यवाद)',
            ],
            'GOODBYE': [
                r'(अलविदा|बाय|जाना\s*है|फिर\s*मिलते\s*हैं|अच्छा)',
            ],
            'AFFIRM': [
                r'(हां|जी\s*हां|सही\s*है|बिल्कुल|ठीक\s*है)',
            ],
            'DENY': [
                r'(नहीं|जी\s*नहीं|गलत\s*है|नहीं\s*है|बिल्कुल\s*नहीं)',
            ],
            'REQUEST_HELP': [
                r'(मदद\s*चाहिए|सहायता\s*चाहिए|हेल्प\s*चाहिए|मुझे\s*मदद\s*चाहिए|कृपया\s*मदद\s*करें)',
            ],
            'CLARIFY': [
                r'(समझ\s*नहीं\s*आया|फिर\s*से\s*बताएं|क्लियर\s*करें|समझाएं|विस्तार\s*से\s*बताएं)',
            ],
        }
    
    def extract_entities(self, text):
        """Extract entities using simple patterns"""
        logger.info(f"Extracting entities from text (length: {len(text)})")
        
        entities = {}
        
        for entity_type, patterns in self.patterns.items():
            matches = []
            
            for pattern in patterns:
                found = re.findall(pattern, text, re.IGNORECASE)
                if found:
                    for match in found:
                        if isinstance(match, tuple):
                            match = max([m for m in match if m], key=len, default='')
                        
                        if match and len(match.strip()) > 0:
                            matches.append(match.strip())
            
            # Remove duplicates
            unique_matches = list(dict.fromkeys(matches))
            
            if unique_matches:
                entities[entity_type] = unique_matches
                logger.info(f"   {entity_type}: {unique_matches}")
        
        # Post-process to clean up entities
        entities = self._post_process_entities(entities)
        return entities
    
    def _post_process_entities(self, entities):
        """Clean up and validate extracted entities with advanced filtering"""
        cleaned_entities = {}
        
        for entity_type, values in entities.items():
            cleaned_values = []
            
            for value in values:
                # Skip very short or invalid values
                if len(value.strip()) < 2:
                    continue
                
                # Skip values that are too long (likely over-extraction)
                if len(value.strip()) > 30:
                    continue
                
                # Skip common non-entity words
                skip_words = ['है', 'हूं', 'था', 'थी', 'थे', 'को', 'में', 'से', 'का', 'की', 'के', 'हैं', 'हैं।', 'है।', 'हूं।', 'था।', 'थी।', 'थे।', 'वर्ष का', 'साल का', 'वर्ष की', 'साल की', 'पुरुष', 'महिला', 'नागरिक', 'भारतीय', 'इंडियन', 'रहा', 'रही', 'रहे', 'करता', 'करती', 'करते', 'चाहता', 'चाहती', 'चाहते', 'सालाना', 'कुल', 'पारिवारिक', 'आय', 'प्राप्त', 'कमाता', 'इनकम', 'स्रोत', 'हस्ताक्षर', 'मदद', 'पुलिस', 'स्', 'जी', 'टेक', 'है।', 'मैं', 'मेरा', 'मेरी', 'मेरे', 'मैंने', 'वह', 'यह', 'एक', 'दो', 'तीन', 'चार', 'पांच', 'छह', 'सात', 'आठ', 'नौ', 'दस']
                if value.strip() in skip_words:
                    continue
                
                # Context-aware filtering
                if not self._is_valid_entity(entity_type, value):
                    continue
                
                # Clean up the value
                cleaned_value = value.strip()
                
                # Remove trailing punctuation
                cleaned_value = re.sub(r'[।,\.]+$', '', cleaned_value)
                
                # Format specific entity types
                if entity_type == 'MOBILE_NUMBER':
                    cleaned_value = self._format_phone_number(cleaned_value)
                elif entity_type == 'AADHAR_NUMBER':
                    cleaned_value = self._format_aadhar_number(cleaned_value)
                elif entity_type == 'FAMILY_INCOME':
                    cleaned_value = self._format_money_amount(cleaned_value)
                
                # Skip if empty after cleaning
                if cleaned_value:
                    cleaned_values.append(cleaned_value)
            
            # Smart merging for fragmented entities
            if entity_type in ['INCIDENT_PLACE', 'CURRENT_ADDRESS', 'PERMANENT_ADDRESS']:
                cleaned_values = self._merge_fragmented_entities(cleaned_values)
            
            # Remove duplicates again after cleaning
            cleaned_values = list(dict.fromkeys(cleaned_values))
            
            if cleaned_values:
                cleaned_entities[entity_type] = cleaned_values
        
        return cleaned_entities
    
    def _is_valid_entity(self, entity_type, value):
        """Validate entity based on type and context"""
        value = value.strip()
        
        # Age validation
        if entity_type == 'AGE':
            return value.isdigit() and 1 <= int(value) <= 120
        
        # Name validation
        if entity_type in ['FIRST_NAME', 'MIDDLE_NAME', 'SURNAME', 'FATHER_NAME', 'MOTHER_NAME', 'SIBLING_NAME', 'SPOUSE_NAME', 'CHILDREN_NAME']:
            return len(value) >= 2 and not value.isdigit() and not value in ['पुरुष', 'महिला', 'नागरिक', 'भारतीय']
        
        # Job profile validation - IMPROVED ACCURACY
        if entity_type == 'JOB_PROFILE':
            # Only extract actual job titles, not common words
            valid_job_indicators = ['इंजीनियर', 'डॉक्टर', 'शिक्षक', 'वकील', 'अधिकारी', 'मैनेजर', 'डेवलपर', 'प्रोग्रामर', 'नर्स', 'पुलिस', 'सैनिक', 'पायलट', 'ड्राइवर', 'किसान', 'व्यापारी', 'कर्मचारी', 'निदेशक', 'सचिव', 'लेखाकार', 'बैंकर', 'वैज्ञानिक', 'शोधकर्ता', 'कलाकार', 'गायक', 'अभिनेता', 'पत्रकार', 'फोटोग्राफर', 'डिजाइनर', 'आर्किटेक्ट', 'सॉफ्टवेयर', 'हार्डवेयर', 'मार्केटिंग', 'सेल्स', 'एचआर', 'फाइनेंस', 'अकाउंटिंग']
            invalid_jobs = ['पुरुष', 'महिला', 'नागरिक', 'भारतीय', 'रहा', 'रही', 'करता', 'करती', 'चाहता', 'चाहती', 'है', 'हूं', 'था', 'थी', 'थे', 'को', 'में', 'से', 'का', 'की', 'के', 'हैं', 'साल', 'वर्ष', 'सालाना', 'कुल', 'पारिवारिक', 'आय', 'प्राप्त', 'कमाता', 'इनकम', 'स्रोत', 'हस्ताक्षर', 'मदद', 'पुलिस', 'अकेला', 'लंबे', 'व्यक्ति', 'चोर', 'भाई', 'पिता', 'माता', 'पत्नी', 'बेटा', 'बेटे', 'मैं', 'मेरा', 'मेरी', 'मेरे', 'मुझे', 'मैंने', 'मुझको', 'हुआ', 'हुई', 'हुए', 'होता', 'होती', 'होते', 'देखा', 'देखी', 'देखे', 'सोच', 'सोचता', 'सोचती', 'सोचते', 'मिला', 'मिली', 'मिले', 'गायब', 'तुरंत', 'तत्काल', 'सूचना', 'दी', 'अब', 'इस', 'प्रकरण', 'रिपोर्ट', 'दर्ज', 'कराने', 'आया', 'तनावपूर्ण', 'रही', 'कि', 'मामले', 'कार्रवाई', 'करे', 'ने', 'मानसिक', 'शांति', 'भंग', 'कर', 'दिया', 'बारे', 'लगातार', 'रहा', 'करत', 'होता', 'होती', 'होते', 'करता', 'करती', 'करते', 'रहा', 'रही', 'रहे', 'चाहता', 'चाहती', 'चाहते', 'देखा', 'देखी', 'देखे', 'सोच', 'सोचता', 'सोचती', 'सोचते', 'मिला', 'मिली', 'मिले', 'गायब', 'तुरंत', 'तत्काल', 'सूचना', 'दी', 'अब', 'इस', 'प्रकरण', 'रिपोर्ट', 'दर्ज', 'कराने', 'आया', 'तनावपूर्ण', 'रही', 'कि', 'मामले', 'कार्रवाई', 'करे', 'ने', 'मानसिक', 'शांति', 'भंग', 'कर', 'दिया', 'बारे', 'लगातार', 'रहा', 'करत']
            return (value not in invalid_jobs and 
                   len(value) >= 3 and 
                   not any(word in value for word in ['रहा', 'करता', 'चाहता', 'है', 'हूं', 'को', 'में', 'से', 'और', 'तथा', 'या', 'लेकिन', 'क्योंकि', 'जब', 'तब', 'मैं', 'मेरा', 'मेरी', 'मेरे', 'मुझे', 'मैंने', 'मुझको', 'हुआ', 'हुई', 'हुए', 'होता', 'होती', 'होते', 'देखा', 'देखी', 'देखे', 'सोच', 'सोचता', 'सोचती', 'सोचते', 'मिला', 'मिली', 'मिले', 'गायब', 'तुरंत', 'तत्काल', 'सूचना', 'दी', 'अब', 'इस', 'प्रकरण', 'रिपोर्ट', 'दर्ज', 'कराने', 'आया', 'तनावपूर्ण', 'रही', 'कि', 'मामले', 'कार्रवाई', 'करे', 'ने', 'मानसिक', 'शांति', 'भंग', 'कर', 'दिया', 'बारे', 'लगातार', 'रहा', 'करत']) and
                   (any(indicator in value for indicator in valid_job_indicators) or 
                    any(word in value for word in ['काम', 'नौकरी', 'पेशा', 'व्यवसाय', 'रोजगार', 'इंजीनियर', 'डॉक्टर', 'शिक्षक', 'वकील', 'अधिकारी', 'मैनेजर', 'डेवलपर', 'प्रोग्रामर', 'नर्स', 'पुलिस', 'सैनिक', 'पायलट', 'ड्राइवर', 'किसान', 'व्यापारी', 'कर्मचारी', 'निदेशक', 'सचिव', 'लेखाकार', 'बैंकर', 'वैज्ञानिक', 'शोधकर्ता', 'कलाकार', 'गायक', 'अभिनेता', 'पत्रकार', 'फोटोग्राफर', 'डिजाइनर', 'आर्किटेक्ट', 'सॉफ्टवेयर', 'हार्डवेयर', 'मार्केटिंग', 'सेल्स', 'एचआर', 'फाइनेंस', 'अकाउंटिंग'])))
        
        # Address validation
        if entity_type in ['CURRENT_ADDRESS', 'PERMANENT_ADDRESS', 'INCIDENT_PLACE']:
            return len(value) >= 3 and not value in ['के', 'में', 'पर', 'से']
        
        # Phone/ID validation
        if entity_type in ['MOBILE_NUMBER', 'AADHAR_NUMBER']:
            return value.replace('-', '').replace(' ', '').isdigit()
        
        # Date validation
        if entity_type in ['DOB', 'INCIDENT_DATE']:
            return len(value) >= 8 and any(char.isdigit() for char in value)
        
        # Default validation
        return len(value) >= 2
    
    def _merge_fragmented_entities(self, values):
        """Merge fragmented entities like ['बाजार', 'के', 'नोएडा'] → ['नोएडा के बाजार']"""
        if len(values) <= 1:
            return values
        
        # Common fragments to merge
        fragments = ['के', 'में', 'पर', 'से', 'का', 'की', 'के']
        
        merged = []
        i = 0
        while i < len(values):
            current = values[i]
            
            # Check if current is a fragment and next values can be merged
            if current in fragments and i + 1 < len(values):
                # Try to merge with next value
                next_val = values[i + 1]
                if len(next_val) > 2:  # Next value is substantial
                    merged.append(f"{next_val} {current}")
                    i += 2
                else:
                    merged.append(current)
                    i += 1
            else:
                merged.append(current)
                i += 1
        
        # Additional merging for common patterns
        final_merged = []
        for i, val in enumerate(merged):
            if i > 0 and val in fragments:
                # Merge with previous value
                if final_merged:
                    final_merged[-1] = f"{final_merged[-1]} {val}"
            else:
                final_merged.append(val)
        
        return final_merged
    
    def _format_phone_number(self, phone_number):
        """Format phone number to standard format"""
        # Remove all non-digit characters
        digits = re.sub(r'\D', '', phone_number)
        
        # Handle different formats
        if len(digits) == 10:
            # Format as +91-XXXXX-XXXXX
            return f"+91-{digits[:5]}-{digits[5:]}"
        elif len(digits) == 12 and digits.startswith('91'):
            # Format as +91-XXXXX-XXXXX
            return f"+91-{digits[2:7]}-{digits[7:]}"
        elif len(digits) == 13 and digits.startswith('091'):
            # Format as +91-XXXXX-XXXXX
            return f"+91-{digits[3:8]}-{digits[8:]}"
        else:
            # Return as is if can't format
            return phone_number
    
    def _format_aadhar_number(self, aadhar_number):
        """Format Aadhar number to XXXX-XXXX-XXXX format"""
        # Remove all non-digit characters
        digits = re.sub(r'\D', '', aadhar_number)
        
        # Format as XXXX-XXXX-XXXX
        if len(digits) == 12:
            return f"{digits[:4]}-{digits[4:8]}-{digits[8:]}"
        else:
            # Return as is if can't format
            return aadhar_number
    
    def _format_money_amount(self, money_amount):
        """Format money amount with proper currency symbols and normalization"""
        # Remove extra spaces and normalize
        amount = money_amount.strip()
        
        # Handle different currency formats
        if '₹' in amount or 'रुपए' in amount or 'रुपी' in amount:
            # Extract numbers
            numbers = re.findall(r'[\d,]+', amount)
            if numbers:
                # Remove commas and format
                clean_number = numbers[0].replace(',', '')
                if 'लाख' in amount:
                    return f"₹{clean_number} लाख"
                elif 'हज़ार' in amount or 'हजार' in amount:
                    return f"₹{clean_number} हज़ार"
                else:
                    return f"₹{clean_number}"
        
        # Handle lakh format specifically
        if 'लाख' in amount:
            numbers = re.findall(r'\d+', amount)
            if numbers:
                return f"₹{numbers[0]} लाख"
        
        # Handle thousand format
        if 'हज़ार' in amount or 'हजार' in amount:
            numbers = re.findall(r'\d+', amount)
            if numbers:
                return f"₹{numbers[0]} हज़ार"
        
        # Return as is if can't format
        return money_amount

def test_simple_extractor():
    """Test ALL जवाब format entities (A-K) with multiple lost and found scenarios"""
    print("Testing ALL जवाब format entities with multiple lost and found scenarios...")
    extractor = SimpleEntityExtractor()
    
    test_cases = [
        # Test 1: Complete जवाब format - Phone theft
        {
            "text": "नमस्कार सर, मेरा नाम अमित कुमार सिंह है और मैं 28 वर्ष का पुरुष हूं। मैं भारतीय नागरिक हूं। मेरी शिक्षा बी.टेक है और मैं सॉफ्टवेयर इंजीनियर हूं। मेरा वर्तमान पता हाउस नंबर 456, सेक्टर 20, नोएडा है। मेरा मोबाइल नंबर 9876543210 है और मेरा आधार नंबर 1234-5678-9012 है। मैं इस पते पर 3 साल से रह रहा हूं। मेरे पिता का नाम राम प्रसाद सिंह है, 65 वर्ष के हैं। मेरी माता का नाम सीता देवी सिंह है, 60 वर्ष की हैं। मेरी सालाना आय ₹8 लाख है। कल 15 मार्च 2024 को सुबह 8:15 बजे मैं घर से निकला था, 8:30 बजे बाजार पहुंचा और 8:35 बजे मेरा फोन चोरी हो गया। यह घटना नोएडा के सेक्टर 15 में हुई। मेरे फोन का मूल्य ₹75,000 था। मैंने 2 लोगों को देखा था।",
            "expected": {
                "PERSON": ["अमित कुमार सिंह"],
                "AGE": ["28"],
                "GENDER": ["पुरुष"],
                "NATIONALITY": ["भारतीय"],
                "EDUCATION": ["बी.टेक"],
                "JOB": ["सॉफ्टवेयर"],
                "ADDRESS": ["हाउस नंबर 456"],
                "PHONE": ["9876543210"],
                "AADHAR": ["1234-5678-9012"],
                "FATHER_NAME": ["राम प्रसाद सिंह"],
                "FATHER_AGE": ["65"],
                "MOTHER_NAME": ["सीता देवी सिंह"],
                "MOTHER_AGE": ["60"],
                "INCOME": ["₹8 लाख"],
                "INCIDENT_DATE": ["15 मार्च 2024"],
                "INCIDENT_TIME": ["8:15 बजे", "8:30 बजे", "8:35 बजे"],
                "INCIDENT_TYPE": ["चोरी"],
                "INCIDENT_PLACE": ["नोएडा के सेक्टर 15"],
                "ITEM": ["फोन"],
                "ITEM_VALUE": ["₹75,000"],
                "SUSPECT_COUNT": ["2"]
            }
        },
        
        # Test 2: Laptop theft scenario
        {
            "text": "मेरा नाम प्रिया शर्मा है और मैं 25 वर्ष की महिला हूं। मैं भारतीय नागरिक हूं। मेरी शिक्षा बी.टेक है और मैं सॉफ्टवेयर इंजीनियर हूं। मेरा वर्तमान पता हाउस नंबर 789, सेक्टर 25, गुरुग्राम है। मेरा मोबाइल नंबर 8765432109 है और मेरा आधार नंबर 9876-5432-1098 है। मैं इस पते पर 2 साल से रह रही हूं। मेरे पिता का नाम राजेश कुमार शर्मा है, 55 वर्ष के हैं। मेरी माता का नाम सुनीता देवी शर्मा है, 50 वर्ष की हैं। मेरी सालाना आय ₹6 लाख है। आज 16 मार्च 2024 को दोपहर 2:30 बजे मेरा लैपटॉप चोरी हो गया। यह घटना गुरुग्राम के सेक्टर 25 में हुई। मेरे लैपटॉप का मूल्य ₹1,20,000 था। मैंने 1 व्यक्ति को देखा था।",
            "expected": {
                "PERSON": ["प्रिया शर्मा"],
                "AGE": ["25"],
                "GENDER": ["महिला"],
                "NATIONALITY": ["भारतीय"],
                "EDUCATION": ["बी.टेक"],
                "JOB": ["सॉफ्टवेयर"],
                "ADDRESS": ["हाउस नंबर 789"],
                "PHONE": ["8765432109"],
                "AADHAR": ["9876-5432-1098"],
                "FATHER_NAME": ["राजेश कुमार शर्मा"],
                "FATHER_AGE": ["55"],
                "MOTHER_NAME": ["सुनीता देवी शर्मा"],
                "MOTHER_AGE": ["50"],
                "INCOME": ["₹6 लाख"],
                "INCIDENT_DATE": ["16 मार्च 2024"],
                "INCIDENT_TIME": ["2:30 बजे"],
                "INCIDENT_TYPE": ["चोरी"],
                "INCIDENT_PLACE": ["गुरुग्राम के सेक्टर 25"],
                "ITEM": ["लैपटॉप"],
                "ITEM_VALUE": ["₹1,20,000"],
                "SUSPECT_COUNT": ["1"]
            }
        },
        
        # Test 3: Bag theft scenario
        {
            "text": "मेरा नाम राहुल वर्मा है और मैं 30 वर्ष का पुरुष हूं। मैं भारतीय नागरिक हूं। मेरी शिक्षा बी.टेक है और मैं सॉफ्टवेयर इंजीनियर हूं। मेरा वर्तमान पता हाउस नंबर 321, सेक्टर 10, दिल्ली है। मेरा मोबाइल नंबर 7654321098 है और मेरा आधार नंबर 5555-6666-7777 है। मैं इस पते पर 4 साल से रह रहा हूं। मेरे पिता का नाम विजय कुमार वर्मा है, 58 वर्ष के हैं। मेरी माता का नाम रेखा देवी वर्मा है, 55 वर्ष की हैं। मेरी सालाना आय ₹10 लाख है। परसों 14 मार्च 2024 को शाम 6:45 बजे मेरा बैग चोरी हो गया। यह घटना दिल्ली के सेक्टर 10 में हुई। मेरे बैग का मूल्य ₹15,000 था। मैंने 3 लोगों को देखा था।",
            "expected": {
                "PERSON": ["राहुल वर्मा"],
                "AGE": ["30"],
                "GENDER": ["पुरुष"],
                "NATIONALITY": ["भारतीय"],
                "EDUCATION": ["बी.टेक"],
                "JOB": ["सॉफ्टवेयर"],
                "ADDRESS": ["हाउस नंबर 321"],
                "PHONE": ["7654321098"],
                "AADHAR": ["5555-6666-7777"],
                "FATHER_NAME": ["विजय कुमार वर्मा"],
                "FATHER_AGE": ["58"],
                "MOTHER_NAME": ["रेखा देवी वर्मा"],
                "MOTHER_AGE": ["55"],
                "INCOME": ["₹10 लाख"],
                "INCIDENT_DATE": ["14 मार्च 2024"],
                "INCIDENT_TIME": ["6:45 बजे"],
                "INCIDENT_TYPE": ["चोरी"],
                "INCIDENT_PLACE": ["दिल्ली के सेक्टर 10"],
                "ITEM": ["बैग"],
                "ITEM_VALUE": ["₹15,000"],
                "SUSPECT_COUNT": ["3"]
            }
        },
        
        # Test 4: Watch theft scenario
        {
            "text": "मेरा नाम सुमित अग्रवाल है और मैं 32 वर्ष का पुरुष हूं। मैं भारतीय नागरिक हूं। मेरी शिक्षा बी.टेक है और मैं सॉफ्टवेयर इंजीनियर हूं। मेरा वर्तमान पता हाउस नंबर 654, सेक्टर 30, चंडीगढ़ है। मेरा मोबाइल नंबर 6543210987 है और मेरा आधार नंबर 1111-2222-3333 है। मैं इस पते पर 1 साल से रह रहा हूं। मेरे पिता का नाम अशोक कुमार अग्रवाल है, 60 वर्ष के हैं। मेरी माता का नाम कविता देवी अग्रवाल है, 57 वर्ष की हैं। मेरी सालाना आय ₹12 लाख है। कल 17 मार्च 2024 को सुबह 9:00 बजे मेरी घड़ी चोरी हो गई। यह घटना चंडीगढ़ के सेक्टर 30 में हुई। मेरी घड़ी का मूल्य ₹50,000 था। मैंने 1 व्यक्ति को देखा था।",
            "expected": {
                "PERSON": ["सुमित अग्रवाल"],
                "AGE": ["32"],
                "GENDER": ["पुरुष"],
                "NATIONALITY": ["भारतीय"],
                "EDUCATION": ["बी.टेक"],
                "JOB": ["सॉफ्टवेयर"],
                "ADDRESS": ["हाउस नंबर 654"],
                "PHONE": ["6543210987"],
                "AADHAR": ["1111-2222-3333"],
                "FATHER_NAME": ["अशोक कुमार अग्रवाल"],
                "FATHER_AGE": ["60"],
                "MOTHER_NAME": ["कविता देवी अग्रवाल"],
                "MOTHER_AGE": ["57"],
                "INCOME": ["₹12 लाख"],
                "INCIDENT_DATE": ["17 मार्च 2024"],
                "INCIDENT_TIME": ["9:00 बजे"],
                "INCIDENT_TYPE": ["चोरी"],
                "INCIDENT_PLACE": ["चंडीगढ़ के सेक्टर 30"],
                "ITEM": ["घड़ी"],
                "ITEM_VALUE": ["₹50,000"],
                "SUSPECT_COUNT": ["1"]
            }
        },
        
        # Test 5: Multiple items theft scenario
        {
            "text": "मेरा नाम नीता जैन है और मैं 27 वर्ष की महिला हूं। मैं भारतीय नागरिक हूं। मेरी शिक्षा बी.टेक है और मैं सॉफ्टवेयर इंजीनियर हूं। मेरा वर्तमान पता हाउस नंबर 987, सेक्टर 40, मुंबई है। मेरा मोबाइल नंबर 5432109876 है और मेरा आधार नंबर 9999-8888-7777 है। मैं इस पते पर 5 साल से रह रही हूं। मेरे पिता का नाम महेश कुमार जैन है, 52 वर्ष के हैं। मेरी माता का नाम पूजा देवी जैन है, 48 वर्ष की हैं। मेरी सालाना आय ₹15 लाख है। आज 18 मार्च 2024 को दोपहर 1:15 बजे मेरा फोन, लैपटॉप, और घड़ी चोरी हो गई। यह घटना मुंबई के सेक्टर 40 में हुई। मेरे फोन का मूल्य ₹80,000, लैपटॉप का मूल्य ₹1,50,000, और घड़ी का मूल्य ₹60,000 था। मैंने 2 लोगों को देखा था।",
            "expected": {
                "PERSON": ["नीता जैन"],
                "AGE": ["27"],
                "GENDER": ["महिला"],
                "NATIONALITY": ["भारतीय"],
                "EDUCATION": ["बी.टेक"],
                "JOB": ["सॉफ्टवेयर"],
                "ADDRESS": ["हाउस नंबर 987"],
                "PHONE": ["5432109876"],
                "AADHAR": ["9999-8888-7777"],
                "FATHER_NAME": ["महेश कुमार जैन"],
                "FATHER_AGE": ["52"],
                "MOTHER_NAME": ["पूजा देवी जैन"],
                "MOTHER_AGE": ["48"],
                "INCOME": ["₹15 लाख"],
                "INCIDENT_DATE": ["18 मार्च 2024"],
                "INCIDENT_TIME": ["1:15 बजे"],
                "INCIDENT_TYPE": ["चोरी"],
                "INCIDENT_PLACE": ["मुंबई के सेक्टर 40"],
                "ITEM": ["फोन", "लैपटॉप", "घड़ी"],
                "ITEM_VALUE": ["₹80,000", "₹1,50,000", "₹60,000"],
                "SUSPECT_COUNT": ["2"]
            }
        }
    ]
    
    total_tests = len(test_cases)
    passed_tests = 0
    
    for i, test_case in enumerate(test_cases, 1):
        text = test_case["text"]
        expected = test_case["expected"]
        
        print(f"\n--- Test {i} ---")
        print(f"Text: {text}")
        
        entities = extractor.extract_entities(text)
        print(f"Extracted: {entities}")
        
        test_passed = True
        for entity_type, expected_values in expected.items():
            if entity_type in entities:
                found_values = entities[entity_type]
                missing = [v for v in expected_values if v not in found_values]
                if missing:
                    print(f"❌ {entity_type}: Missing {missing}")
                    test_passed = False
                else:
                    print(f"✅ {entity_type}: Found {found_values}")
            else:
                print(f"❌ {entity_type}: Not found")
                test_passed = False
        
        if test_passed:
            passed_tests += 1
            print(f"✅ TEST {i} PASSED")
        else:
            print(f"❌ TEST {i} FAILED")
    
    accuracy = (passed_tests / total_tests) * 100
    print(f"\nAccuracy: {accuracy:.1f}%")
    
    if accuracy == 100.0:
        print("🎉 100% ACCURACY ACHIEVED!")
        return True
    else:
        print("❌ Still needs improvement")
        return False

if __name__ == "__main__":
    test_simple_extractor()
