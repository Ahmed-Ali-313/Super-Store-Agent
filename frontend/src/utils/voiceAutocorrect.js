/**
 * Voice Command Autocorrect Utility
 * Handles common speech recognition misrecognitions for supermarket context
 */

// Word-level corrections (will match whole words only)
const wordCorrections = {
  // Product names - Common misrecognitions
  'dollar': 'Dalda',
  'dollars': 'Dalda',
  'daldo': 'Dalda',
  'dalda': 'Dalda',
  'dada': 'Dalda',
  'older': 'Olpers',
  'olper': 'Olpers',
  'helpers': 'Olpers',
  'all purse': 'Olpers',
  'alphas': 'Olpers',
  'alpers': 'Olpers',
  'opus': 'Olpers',
  'nestle': 'Nestle',
  'national': 'National',
  'surfex': 'Surf Excel',
  'lucks': 'Lux',
  'locks': 'Lux',
  'head and shoulders': 'Head & Shoulders',
  'colgate': 'Colgate',
  'lifebuoy': 'Lifebuoy',
  'safeguard': 'Safeguard',
  
  // Common action words
  'by': 'buy',
  'bye': 'buy',
  'buoy': 'buy',
  'cell': 'sell',
  'show': 'show',
  'find': 'find',
  'search': 'search',
  'add': 'add',
  'at': 'add', // "at product" -> "add product"
  'delete': 'delete',
  'remove': 'remove',
  'update': 'update',
  
  // Product categories
  'milk': 'milk',
  'melk': 'milk',
  'cooking oil': 'cooking oil',
  'cooking all': 'cooking oil',
  'cook in oil': 'cooking oil',
  'ghee': 'ghee',
  'g': 'ghee',
  'gee': 'ghee',
  'she': 'ghee',
  'soap': 'soap',
  'soapy': 'soap',
  'shampoo': 'shampoo',
  'shampu': 'shampoo',
  'toothpaste': 'toothpaste',
  'tooth paste': 'toothpaste',
  'detergent': 'detergent',
  'washing powder': 'washing powder',
  
  // Location words
  'isle': 'aisle',
  'i\'ll': 'aisle',
  'ill': 'aisle',
  'shell': 'shelf',
  'self': 'shelf',
  'section': 'section',
  'location': 'location',
  
  // Price/stock words
  'prize': 'price',
  'prizes': 'prices',
  'pricing': 'pricing',
  'stock': 'stock',
  'stalk': 'stock',
  'stocks': 'stock',
  'inventory': 'inventory',
  'in Venturi': 'inventory',
  'in ventory': 'inventory',
  'available': 'available',
  'availability': 'availability',
  
  // Question words
  'what\'s': 'what is',
  'where\'s': 'where is',
  'how\'s': 'how is',
  'whats': 'what is',
  'hows': 'how is',
  
  // Common phrases
  'details': 'details',
  'detail': 'details',
  'detials': 'details',
  'information': 'information',
  'info': 'info',
  
  // Numbers (context-dependent, be careful)
  'won': 'one',
  'too': 'two',
  'tree': 'three',
  'for': 'four',
  'fore': 'four',
  'ate': 'eight',
  'nein': 'nine',
  'tin': 'ten',
};

// Phrase-level corrections (matches phrases)
const phraseCorrections = {
  // Product-specific phrases
  'dalda g': 'Dalda Ghee',
  'dalda ghee': 'Dalda Ghee',
  'dollar g': 'Dalda Ghee',
  'dollar ghee': 'Dalda Ghee',
  'all personal': 'Olpers Milk',
  'old person': 'Olpers',
  'old purse': 'Olpers',
  'olpers milk': 'Olpers Milk',
  'helpers milk': 'Olpers Milk',
  'all personal milk': 'Olpers Milk',
  'cooking all': 'cooking oil',
  'cook in all': 'cooking oil',
  'dalda cooking oil': 'Dalda Cooking Oil',
  'dollar cooking oil': 'Dalda Cooking Oil',
  
  // Command phrases
  'add to cart': 'add to cart',
  'at two card': 'add to cart',
  'add two card': 'add to cart',
  'had to cart': 'add to cart',
  'show me': 'show me',
  'show mi': 'show me',
  'i want': 'I want',
  'i need': 'I need',
  'i want to buy': 'I want to buy',
  'i want to purchase': 'I want to buy',
  'i need to buy': 'I need to buy',
  'show me its': 'show me its',
  'show me it\'s': 'show me its',
  'give me': 'give me',
  'tell me': 'tell me',
  
  // Admin phrases
  'at product': 'add product',
  'add product': 'add product',
  'had product': 'add product',
  'delete product': 'delete product',
  'update stock': 'update stock',
  'show inventory': 'show inventory',
  'show in Venturi': 'show inventory',
  'show in ventory': 'show inventory',
  'all products': 'all products',
  'old products': 'all products',
  'list products': 'list products',
  'list all': 'list all',
  
  // Questions
  'what is the price': 'what is the price',
  'what\'s the price': 'what is the price',
  'whats the price': 'what is the price',
  'how much': 'how much',
  'how much is': 'how much is',
  'where is': 'where is',
  'where can i find': 'where can I find',
  'is it available': 'is it available',
  'is available': 'is available',
  'do you have': 'do you have',
  
  // Grammar fixes
  'it\'s details': 'its details',
  'its detail': 'its details',
  'there price': 'their price',
  'they\'re price': 'their price',
};

/**
 * Apply autocorrection to voice input text
 * @param {string} text - The raw transcribed text
 * @returns {string} - Corrected text
 */
export function voiceAutocorrect(text) {
  if (!text) return text;
  
  let corrected = text;
  
  // First apply phrase corrections (longer matches first)
  const sortedPhrases = Object.entries(phraseCorrections)
    .sort((a, b) => b[0].length - a[0].length);
  
  for (const [wrong, right] of sortedPhrases) {
    const regex = new RegExp(escapeRegex(wrong), 'gi');
    corrected = corrected.replace(regex, right);
  }
  
  // Then apply word-level corrections with word boundaries
  for (const [wrong, right] of Object.entries(wordCorrections)) {
    // Use word boundary matching for single words
    const regex = new RegExp(`\\b${escapeRegex(wrong)}\\b`, 'gi');
    corrected = corrected.replace(regex, right);
  }
  
  // Clean up extra spaces
  corrected = corrected.replace(/\s+/g, ' ').trim();
  
  // Capitalize first letter
  if (corrected.length > 0) {
    corrected = corrected.charAt(0).toUpperCase() + corrected.slice(1);
  }
  
  return corrected;
}

/**
 * Escape special regex characters
 */
function escapeRegex(string) {
  return string.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

/**
 * Add custom correction at runtime
 */
export function addCorrection(wrong, right, isPhrase = false) {
  if (isPhrase) {
    phraseCorrections[wrong.toLowerCase()] = right;
  } else {
    wordCorrections[wrong.toLowerCase()] = right;
  }
}

export default voiceAutocorrect;
