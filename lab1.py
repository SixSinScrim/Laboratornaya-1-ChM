import time


def power_naive(a, y, b):
    result = 1
    for i in range(y):
        result = result * a % b
    return result


def count_naive(a, b, c):
    answer = 0
    for y in range(b):
        if power_naive(a, y, b) == c:
            answer += 1
    return answer


def count_fastpow(a, b, c):
    answer = 0
    for y in range(b):
        if pow(a, y, b) == c:
            answer += 1
    return answer


def count_iter(a, b, c):
    answer = 0
    remainder = 1
    for y in range(b):
        if remainder == c:
            answer += 1
        remainder = remainder * a % b
    return answer


def sparse_y(b):
    values = set()
    for i in range(500):
        values.add(i * (b - 1) // 499)
    return values


def count_sp_naive(a, b, c):
    answer = 0
    for y in sparse_y(b):
        if power_naive(a, y, b) == c:
            answer += 1
    return answer


def count_sp_fastpow(a, b, c):
    answer = 0
    for y in sparse_y(b):
        if pow(a, y, b) == c:
            answer += 1
    return answer


def count_sp_iter(a, b, c):
    answer = 0
    remainder = 1
    selected = sparse_y(b)
    for y in range(b):
        if y in selected and remainder == c:
            answer += 1
        remainder = remainder * a % b
    return answer


def neighbors(a, b, c):
    points = [((a - 1) % b, b, c), ((a + 1) % b, b, c),
              (a, b, (c - 1) % b), (a, b, (c + 1) % b)]
    if b > 2:
        points.append((a % (b - 1), b - 1, c % (b - 1)))
    points.append((a % (b + 1), b + 1, c % (b + 1)))
    return points


def kappa(a, b, c, counter=count_iter):
    point = (a, b, c)
    original = counter(a, b, c)
    biggest = 0
    for changed in neighbors(a, b, c):
        parameter_change = 0
        for old, new in zip(point, changed):
            part = abs(new - old) / max(abs(old), 1)
            parameter_change = max(parameter_change, part)
        if parameter_change == 0:
            continue
        answer_change = abs(counter(*changed) - original) / max(original, 1)
        biggest = max(biggest, answer_change / parameter_change)
    return biggest


def timed(function, a, b, c):
    start = time.perf_counter()
    answer = function(a, b, c)
    seconds = time.perf_counter() - start
    return answer, seconds


if __name__ == "__main__":
    print("Проверка трёх способов:")
    for a, b, c in [(2, 7, 4), (2, 7, 3), (3, 11, 1), (0, 7, 0), (0, 7, 1)]:
        print((a, b, c), count_naive(a, b, c), count_fastpow(a, b, c), count_iter(a, b, c))

    print("\nВремя на полном диапазоне, секунды:")
    for b in [100, 300, 1000, 3000, 10000]:
        naive = timed(count_naive, 2, b, 1)[1]
        fast = timed(count_fastpow, 2, b, 1)[1]
        iterative = timed(count_iter, 2, b, 1)[1]
        print(b, round(naive, 6), round(fast, 6), round(iterative, 6))

    print("\nПримеры изменения c: a, b, N(c=0), N(c=1)")
    for b in [7, 11, 13, 17]:
        for a in [2, 3, 5]:
            print(a, b, count_iter(a, b, 0), count_iter(a, b, 1))

    print("\nЧисла обусловленности:")
    points = [(2, 7, 3), (2, 7, 4), (3, 11, 1), (0, 7, 0), (0, 7, 1),
              (2, 8, 3), (2, 9, 1), (3, 13, 5), (5, 17, 1), (1, 10, 1)]
    for a, b, c in points:
        print((a, b, c), round(kappa(a, b, c), 3))

    zero = 0
    multiple = 0
    maximum = 0
    max_point = None
    stable = None
    for b in range(2, 51):
        for a in range(b):
            for c in range(b):
                answer = count_iter(a, b, c)
                if answer == 0:
                    zero += 1
                if answer >= 2:
                    multiple += 1
                value = kappa(a, b, c)
                if value > maximum:
                    maximum = value
                    max_point = (a, b, c)
                if stable is None and b > 2 and value == 0:
                    stable = (a, b, c)
    print("\nДля b <= 50: N=0:", zero, "N>=2:", multiple)
    print("Максимальная kappa:", maximum, "в точке", max_point)
    print("Устойчивая точка:", stable)

    print("\nРазреженная модель, проверка трёх способов:")
    for b in [7, 500, 1000, 100000]:
        print(b, count_sp_naive(2, b, 1), count_sp_fastpow(2, b, 1), count_sp_iter(2, b, 1))
    print("При b=10^12, a=1, c=1:", count_sp_fastpow(1, 10**12, 1))
    for b in [10**6, 10**9, 10**12]:
        print("Разреженная kappa при b =", b, ":", kappa(2, b, 1, count_sp_fastpow))

