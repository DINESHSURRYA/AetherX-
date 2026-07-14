import os
import json
import requests
import time

API_KEY = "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"
INVOKE_URL = "https://integrate.api.nvidia.com/v1/chat/completions"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Accept": "application/json",
    "Content-Type": "application/json"
}

SYSTEM_PROMPT = """You are an elite FAANG + ICPC + Codeforces Grandmaster instructor.
Your task is to write a highly detailed tutorial for a single DSA problem as part of the Ultimate One-Week C++ DSA Master Course.

For this problem, provide EXACTLY the following sections professionally formatted in Markdown:
1. Problem Number, Topic, Subtopic, Difficulty, Pattern Used, Prerequisites
2. Problem Statement, Input, Output, Constraints, Example
3. 3 Hints
4. Brute Force Approach (Time/Space Complexity)
5. Better Approach (if applicable)
6. Optimal Approach
7. Complete C++ Solution (Highly optimal, FAANG standard)
8. Line-by-Line Explanation
9. Dry Run Table
10. Common Mistakes & Edge Cases
11. Interview Questions related to it
12. Alternative Solutions & Follow-up Problems

Format the output beautifully with GitHub style Alerts (> [!TIP], > [!WARNING]), code blocks, tables, and emojis.
DO NOT output anything else except the Markdown content.
"""

DAY_1_ARRAYS = [
    "Maximum Subarray Sum (Kadane's Algorithm)", "Two Sum", "Next Permutation", "Trapping Rain Water", "Sort Colors (Dutch National Flag)",
    "Merge Intervals", "Subarray Sum Equals K", "Product of Array Except Self", "Find Minimum in Rotated Sorted Array", "Search in Rotated Sorted Array",
    "3Sum", "Container With Most Water", "Best Time to Buy and Sell Stock", "Longest Consecutive Sequence", "Majority Element",
    "Majority Element II", "Maximum Product Subarray", "Find the Duplicate Number", "Missing Number", "Set Matrix Zeroes",
    "Pascal's Triangle", "Rotate Image", "Spiral Matrix", "Word Search", "Minimum Size Subarray Sum",
    "Median of Two Sorted Arrays", "K-th Largest Element in an Array", "Sliding Window Maximum", "First Missing Positive", "Jump Game",
    "Jump Game II", "Insert Interval", "Merge Sorted Array", "Wiggle Sort II", "Global and Local Inversions",
    "Longest Harmonious Subsequence", "Maximum Average Subarray I", "Maximum Subarray Min-Product", "Continuous Subarray Sum", "Subarray Product Less Than K",
    "Max Consecutive Ones", "Max Consecutive Ones III", "Shortest Unsorted Continuous Subarray", "Find All Duplicates in an Array", "Contains Duplicate",
    "Contains Duplicate II", "Contains Duplicate III", "Array Nesting", "Beautiful Arrangement II", "Count Inversions"
]

DAY_1_STRINGS = [
    "Reverse String", "Valid Palindrome", "Longest Palindromic Substring", "Longest Substring Without Repeating Characters", "String to Integer (atoi)",
    "Implement strStr() (KMP Algorithm)", "Longest Common Prefix", "Valid Anagram", "Group Anagrams", "Valid Parentheses",
    "Generate Parentheses", "Minimum Window Substring", "Find All Anagrams in a String", "Permutation in String", "Count and Say",
    "Decode String", "Roman to Integer", "Integer to Roman", "Edit Distance", "Wildcard Matching",
    "Regular Expression Matching", "Word Break", "Word Break II", "Isomorphic Strings", "Word Pattern",
    "Find the Index of the First Occurrence in a String", "Multiply Strings", "Add Strings", "Reverse Words in a String", "Length of Last Word",
    "Longest Repeating Character Replacement", "Palindromic Substrings", "Decode Ways", "Find K-th Smallest Pair Distance", "Text Justification",
    "Longest Valid Parentheses", "Minimum Add to Make Parentheses Valid", "Score of Parentheses", "Remove Invalid Parentheses", "First Unique Character in a String",
    "Ransom Note", "String Compression", "Is Subsequence", "Distinct Subsequences", "Interleaving String",
    "Shortest Palindrome", "Basic Calculator", "Basic Calculator II", "Find Duplicate File in System", "Longest Absolute File Path"
]

def generate_problem(problem_num, topic, problem_name):
    prompt = f"Topic: {topic}\nProblem {problem_num}: {problem_name}\nPlease generate the complete FAANG-level tutorial for this problem."
    
    payload = {
        "model": "meta/llama-3.1-70b-instruct", 
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 4000,
        "temperature": 0.7,
        "top_p": 0.95
    }

    print(f"Generating [{topic}] Problem {problem_num}: {problem_name}...")
    
    try:
        response = requests.post(INVOKE_URL, headers=HEADERS, json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()
        return data['choices'][0]['message']['content']
    except Exception as e:
        print(f"Error generating {problem_name}: {e}")
        return None

def main():
    # User requested output path: D:\Coding
    base_dir = r"D:\Coding\Ultimate_DSA_Course"
    arrays_dir = os.path.join(base_dir, "Day_1_Arrays")
    strings_dir = os.path.join(base_dir, "Day_1_Strings")
    
    os.makedirs(arrays_dir, exist_ok=True)
    os.makedirs(strings_dir, exist_ok=True)
        
    print(f"Starting Generation. Output directory: {base_dir}")
    
    # Generate Arrays
    for i, problem_name in enumerate(DAY_1_ARRAYS, start=1):
        file_name = f"Problem_{i}_{problem_name.replace(' ', '_').replace('(', '').replace(')', '').replace(':', '')}.md"
        file_path = os.path.join(arrays_dir, file_name)
        
        if not os.path.exists(file_path): # Skip if already generated
            markdown_content = generate_problem(i, "Arrays", problem_name)
            if markdown_content:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(markdown_content)
                print(f"✅ Saved Array Problem {i}")
            time.sleep(2) # rate limit delay
            
    # Generate Strings
    for i, problem_name in enumerate(DAY_1_STRINGS, start=1):
        file_name = f"Problem_{i}_{problem_name.replace(' ', '_').replace('(', '').replace(')', '').replace(':', '')}.md"
        file_path = os.path.join(strings_dir, file_name)
        
        if not os.path.exists(file_path):
            markdown_content = generate_problem(i, "Strings", problem_name)
            if markdown_content:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(markdown_content)
                print(f"✅ Saved String Problem {i}")
            time.sleep(2)
            
    print("\n🎉 Day 1 Batch generation complete! (100 Problems Generated)")

if __name__ == "__main__":
    main()
