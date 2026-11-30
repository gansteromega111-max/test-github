def make_acronym(text: str) -> str:
    words = text.split()
    letters = [w[0].upper() for w in words if len(w) >= 3]
    return "".join(letters)


if __name__ == "__main__":
    print(make_acronym("New York City"))  # NYC
    print(make_acronym("Yanka Kupala State University of Grodno"))  # YKSUG
