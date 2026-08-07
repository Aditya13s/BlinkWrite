from math import dist


class EARCalculator:

    @staticmethod
    def calculate(points):

        horizontal = dist(
            (points[0].x, points[0].y),
            (points[3].x, points[3].y)
        )

        vertical1 = dist(
            (points[1].x, points[1].y),
            (points[5].x, points[5].y)
        )

        vertical2 = dist(
            (points[2].x, points[2].y),
            (points[4].x, points[4].y)
        )

        ear = (vertical1 + vertical2) / (2 * horizontal)

        return ear