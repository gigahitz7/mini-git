"""직접 구현한 정렬. 모두 새 리스트를 돌려주고 원본은 바꾸지 않는다.

key는 비교 기준을 꺼내는 함수다. key만 바꾸면 날짜순도 작성자순도 된다.
"""


def merge_sort(items, key):
    """병합 정렬. 평균·최악 O(n log n), 추가 메모리 O(n), 안정 정렬.

    크기 1, 2, 4, … 묶음을 차례로 합쳐 재귀 없이 끝낸다.
    """
    source = list(items)
    width = 1
    while width < len(source):
        merged = []
        for start in range(0, len(source), 2 * width):
            middle = start + width
            merged.extend(_merge(source[start:middle], source[middle:middle + width], key))
        source = merged
        width *= 2
    return source


def _merge(left, right, key):
    """정렬된 두 묶음을 하나로 합친다.

    같으면 왼쪽을 먼저 꺼낸다. 이 한 줄이 안정 정렬을 만든다.
    """
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if key(right[j]) < key(left[i]):
            result.append(right[j])
            j += 1
        else:
            result.append(left[i])
            i += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def quick_sort(items, key):
    """퀵 정렬. 평균 O(n log n), 최악 O(n²), 안정 정렬이 아니다.

    가운데 값을 기준으로 작은 것·같은 것·큰 것 세 구역으로 나눈다.
    """
    data = list(items)
    pending = [(0, len(data) - 1)]
    while pending:
        low, high = pending.pop()
        if low >= high:
            continue
        pivot = key(data[(low + high) // 2])
        smaller, current, larger = low, low, high
        while current <= larger:
            value = key(data[current])
            if value < pivot:
                data[smaller], data[current] = data[current], data[smaller]
                smaller += 1
                current += 1
            elif pivot < value:
                data[larger], data[current] = data[current], data[larger]
                larger -= 1
            else:
                current += 1
        pending.append((low, smaller - 1))
        pending.append((larger + 1, high))
    return data


def insertion_sort(items, key):
    """삽입 정렬. 평균·최악 O(n²), 이미 정렬돼 있으면 O(n), 안정 정렬."""
    data = list(items)
    for index in range(1, len(data)):
        item, value = data[index], key(data[index])
        position = index
        while position > 0 and value < key(data[position - 1]):
            data[position] = data[position - 1]
            position -= 1
        data[position] = item
    return data
