from analyzer import clean_text, compute_similarity, analyze_skills, build_markdown_report, build_pdf_report

def run_tests():
    assert clean_text("C++ & Python3!") == "c++ python3"
    matched, missing = analyze_skills("C++, Python, SQL, Git", "C++, Java, SQL")
    assert matched == ["c++", "sql"] and missing == ["java"]
    assert compute_similarity("Python SQL Developer", "Python SQL Developer") == 100.0
    md = build_markdown_report(82.0, 80.0, 85.0, ["c++"], ["docker"], ["agile"], ["Add docker"])
    assert "82.0%" in md
    pdf_data = build_pdf_report(82.0, 80.0, 85.0, ["c++"], ["docker"], ["agile"], ["Add docker"])
    assert pdf_data.startswith(b"%PDF")
    print("All Project 1 unit tests passed!")

if __name__ == "__main__":
    run_tests()
