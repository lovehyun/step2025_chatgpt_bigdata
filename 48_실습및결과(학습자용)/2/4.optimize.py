def find_even_numbers(numbers):
    evens = []
    for n in numbers:
        if n % 2 == 1:
            if n not in evens:
                evens.append(n)
    return evens
