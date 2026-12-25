"""두 텍스트를 줄 단위로 비교한다."""


def diff_lines(old, new):
    """(표시, 줄) 목록을 돌려준다. 표시는 ' ' 공통, '-' 삭제, '+' 추가.

    최장 공통 부분 수열(LCS)을 표로 구한 뒤 따라가며 읽는다. O(n × m)
    common[i][j]는 old[i:]와 new[j:]의 공통 줄 수다.
    """
    common = [[0] * (len(new) + 1) for _ in range(len(old) + 1)]
    for i in range(len(old) - 1, -1, -1):
        for j in range(len(new) - 1, -1, -1):
            if old[i] == new[j]:
                common[i][j] = common[i + 1][j + 1] + 1
            else:
                common[i][j] = max(common[i + 1][j], common[i][j + 1])
    result = []
    i = j = 0
    while i < len(old) or j < len(new):
        if i < len(old) and j < len(new) and old[i] == new[j]:
            result.append((" ", old[i]))
            i, j = i + 1, j + 1
        elif j == len(new) or (i < len(old) and common[i + 1][j] >= common[i][j + 1]):
            result.append(("-", old[i]))
            i += 1
        else:
            result.append(("+", new[j]))
            j += 1
    return result
