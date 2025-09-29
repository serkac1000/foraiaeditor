
#!/usr/bin/env python3
"""
Test script for MIT App Inventor RAG system
"""

from rag_system import MITAppInventorRAG

def test_rag_search():
    """Test RAG search functionality"""
    rag = MITAppInventorRAG()
    
    test_queries = [
        "button click",
        "canvas drawing",
        "color properties",
        "layout arrangement",
        "text input"
    ]
    
    print("🧪 Testing RAG search functionality...")
    print("=" * 50)
    
    for query in test_queries:
        print(f"\n🔍 Query: '{query}'")
        results = rag.search_documentation(query, max_results=3)
        
        if results:
            for i, doc in enumerate(results, 1):
                print(f"  {i}. {doc['title']} ({doc['category']} > {doc.get('subcategory', 'General')})")
                print(f"     {doc['content'][:100]}...")
        else:
            print("  No results found")

def test_prompt_enhancement():
    """Test prompt enhancement with RAG"""
    rag = MITAppInventorRAG()
    
    test_prompts = [
        "Create a simple calculator app",
        "Build a drawing app with canvas",
        "Make a quiz app with buttons",
        "Create a colorful button interface"
    ]
    
    print("\n🚀 Testing prompt enhancement...")
    print("=" * 50)
    
    for prompt in test_prompts:
        print(f"\n📝 Original: {prompt}")
        enhanced = rag.get_enhanced_prompt(prompt)
        
        if len(enhanced) > len(prompt):
            print("✅ Enhanced with documentation context")
            # Show first few lines of enhancement
            lines = enhanced.split('\n')
            for line in lines[:5]:
                if line.strip():
                    print(f"   {line}")
            if len(lines) > 5:
                print("   ...")
        else:
            print("ℹ️  No relevant documentation found")

if __name__ == "__main__":
    test_rag_search()
    test_prompt_enhancement()
    print("\n✅ RAG testing complete!")
