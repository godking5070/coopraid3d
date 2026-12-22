using System;

namespace Astella.TwoD
{
    public struct ArenaPoint
    {
        public float X, Y;
        public ArenaPoint(float x, float y) { X = x; Y = y; }
    }

    // World-space geometry shared by 2D telegraphs and their damage checks.
    // Actor bodies are disks. Tangency counts as a hit, including shape endpoints.
    public static class Astella2DCombatRules
    {
        private const double Roundoff = 1e-12;
        public const float IsoYScale = 0.5f;
        public const float TopDownYScale = 0.68f;

        // Axis-aligned clamp inside a rectangular 3/4 top-down boss room (|x| <= halfW, |y| <= halfH).
        public static ArenaPoint ClampToRect(float x, float y, float halfWidth, float halfHeight)
        {
            if (!Finite(x) || !Finite(y) || !Positive(halfWidth) || !Positive(halfHeight))
                return new ArenaPoint(0, 0);
            float cx = x < -halfWidth ? -halfWidth : x > halfWidth ? halfWidth : x;
            float cy = y < -halfHeight ? -halfHeight : y > halfHeight ? halfHeight : y;
            return new ArenaPoint(cx, cy);
        }

        // Radial projection into an origin-centered 2:1 isometric diamond (|x|/halfW + |y|/halfH <= 1).
        public static ArenaPoint ClampToIsometricDiamond(float x, float y, float halfWidth, float halfHeight)
        {
            if (!Finite(x) || !Finite(y) || !Positive(halfWidth) || !Positive(halfHeight))
                return new ArenaPoint(0, 0);
            double norm = Math.Abs((double)x) / halfWidth + Math.Abs((double)y) / halfHeight;
            return norm <= 1 ? new ArenaPoint(x, y) : new ArenaPoint((float)(x / norm), (float)(y / norm));
        }

        public static ArenaPoint ToIsoGround(float screenX, float screenY, float yScale = IsoYScale)
        {
            if (!Finite(screenX) || !Finite(screenY) || !Positive(yScale))
                return new ArenaPoint(0, 0);
            return new ArenaPoint(screenX, screenY / yScale);
        }

        public static ArenaPoint FromIsoGround(float groundX, float groundY, float yScale = IsoYScale)
        {
            if (!Finite(groundX) || !Finite(groundY) || !Positive(yScale))
                return new ArenaPoint(0, 0);
            return new ArenaPoint(groundX, groundY * yScale);
        }

        public static bool IsoCircle(float px, float py, float cx, float cy, float radius, float actorRadius = 0f, float yScale = IsoYScale)
        {
            if (!Positive(yScale)) return false;
            return Circle(px, py / yScale, cx, cy / yScale, radius, actorRadius);
        }

        public static bool IsoDonut(float px, float py, float cx, float cy, float inner, float outer, float actorRadius = 0f, float yScale = IsoYScale)
        {
            if (!Positive(yScale)) return false;
            return Donut(px, py / yScale, cx, cy / yScale, inner, outer, actorRadius);
        }

        public static bool IsoLine(float px, float py, float ax, float ay, float bx, float by, float halfWidth, float actorRadius = 0f, float yScale = IsoYScale)
        {
            if (!Positive(yScale)) return false;
            return Line(px, py / yScale, ax, ay / yScale, bx, by / yScale, halfWidth, actorRadius);
        }

        public static bool IsoCone(float px, float py, float cx, float cy, float dx, float dy, float radius,
            float halfAngleDegrees, float actorRadius = 0f, float yScale = IsoYScale)
        {
            if (!Positive(yScale)) return false;
            return Cone(px, py / yScale, cx, cy / yScale, dx, dy, radius, halfAngleDegrees, actorRadius);
        }

        // FF14 half-room cleave in 2:1 isometric ground coordinates: hits every actor on the
        // (dx, dy) side of the dividing line through (cx, cy), expanded by actorRadius.
        public static bool IsoHalfPlane(float px, float py, float cx, float cy, float dx, float dy,
            float actorRadius = 0f, float yScale = IsoYScale)
        {
            if (!Point(px, py) || !Point(cx, cy) || !Point(dx, dy) || !Nonnegative(actorRadius) || !Positive(yScale))
                return false;
            double len = Math.Sqrt((double)dx * dx + (double)dy * dy);
            if (len == 0) return false;
            double ux = dx / len, uy = dy / len;
            double gx = (double)px - cx, gy = ((double)py - cy) / yScale;
            return gx * ux + gy * uy >= -actorRadius - Roundoff;
        }

        // Lost Ark front counter zone: attacker must stand in front of boss within range and half-angle.
        public static bool IsInFrontCounterCone(float px, float py, float bossX, float bossY,
            float bossDirX, float bossDirY, float maxRange, float halfAngleDegrees = 68f, float yScale = IsoYScale)
        {
            if (!Positive(maxRange) || !Positive(yScale)) return false;
            return IsoCone(px, py, bossX, bossY, bossDirX, bossDirY, maxRange, halfAngleDegrees, 0.35f, yScale);
        }

        // Lost Ark / FF14 positional back attack check in 2:1 isometric ground coordinates.
        public static bool IsBackAttack(float px, float py, float bossX, float bossY,
            float bossDirX, float bossDirY, float halfAngleDegrees = 65f, float yScale = IsoYScale)
        {
            if (!Point(px, py) || !Point(bossX, bossY) || !Point(bossDirX, bossDirY) ||
                !Nonnegative(halfAngleDegrees) || halfAngleDegrees > 180 || !Positive(yScale))
                return false;
            double len = Math.Sqrt((double)bossDirX * bossDirX + (double)bossDirY * bossDirY);
            if (len == 0) return false;
            double bx = -bossDirX / len, by = -bossDirY / len;
            double gx = (double)px - bossX, gy = ((double)py - bossY) / yScale;
            double dist = Math.Sqrt(gx * gx + gy * gy);
            if (dist <= 1e-4) return false;
            double cos = Math.Cos(halfAngleDegrees * (Math.PI / 180.0));
            return (gx * bx + gy * by) >= dist * cos - Roundoff;
        }

        // FF14 stack / share damage split across participating living allies inside the marker.
        public static float SplitStackDamage(float totalDamage, int participants)
        {
            if (!Positive(totalDamage)) return 0f;
            int count = participants < 1 ? 1 : participants;
            return totalDamage / count;
        }

        // FF14 tether stretch break check in 2:1 isometric ground space.
        public static bool IsTetherBroken(float ax, float ay, float bx, float by, float breakDistance, float yScale = IsoYScale)
        {
            if (!Point(ax, ay) || !Point(bx, by) || !Nonnegative(breakDistance) || !Positive(yScale))
                return false;
            double dx = (double)ax - bx, dy = ((double)ay - by) / yScale;
            return dx * dx + dy * dy >= (double)breakDistance * breakDistance - Roundoff;
        }

        // Stage 5 Justitia scale balance rule: equal positive counts on left and right, nobody on center line.
        public static bool EvaluateScaleBalance(int leftCount, int rightCount, int centerCount) =>
            leftCount > 0 && rightCount > 0 && leftCount == rightCount && centerCount == 0;

        // Lost Ark stagger gauge accumulator clamped to [0, required].
        public static float AddStagger(float current, float added, float required)
        {
            if (!Positive(required)) return 0f;
            float baseVal = Finite(current) && current > 0f ? current : 0f;
            float delta = Finite(added) && added > 0f ? added : 0f;
            float sum = baseVal + delta;
            return sum >= required ? required : sum;
        }

        // Radial projection into an origin-centered ellipse, preserving direction.
        // Invalid coordinates or nonpositive axes produce the finite safe origin.
        public static ArenaPoint ClampToEllipse(float x, float y, float radiusX, float radiusY)
        {
            if (!Finite(x) || !Finite(y) || !Positive(radiusX) || !Positive(radiusY))
                return new ArenaPoint(0, 0);
            double nx = (double)x / radiusX, ny = (double)y / radiusY;
            double scale = Math.Sqrt(nx * nx + ny * ny);
            return scale <= 1 ? new ArenaPoint(x, y) : new ArenaPoint((float)(x / scale), (float)(y / scale));
        }

        public static bool Circle(float px, float py, float cx, float cy, float radius, float actorRadius = 0f)
        {
            if (!Point(px, py) || !Point(cx, cy) || !Nonnegative(radius) || !Nonnegative(actorRadius)) return false;
            double x = (double)px - cx, y = (double)py - cy;
            double reach = (double)radius + actorRadius;
            return WithinSquared(x * x + y * y, reach * reach);
        }

        public static bool Donut(float px, float py, float cx, float cy, float inner, float outer, float actorRadius = 0f)
        {
            if (!Point(px, py) || !Point(cx, cy) || !Nonnegative(inner) || !Nonnegative(outer) ||
                !Nonnegative(actorRadius) || inner > outer) return false;
            double x = (double)px - cx, y = (double)py - cy;
            double distance = Math.Sqrt(x * x + y * y);
            return Within(distance, (double)outer + actorRadius) && Within(inner, distance + actorRadius);
        }

        // A line telegraph is a capsule: a segment with circular caps of halfWidth.
        // A zero-length segment is a disk, and zero width is a valid thin segment.
        public static bool Line(float px, float py, float ax, float ay, float bx, float by, float halfWidth, float actorRadius = 0f)
        {
            if (!Point(px, py) || !Point(ax, ay) || !Point(bx, by) || !Nonnegative(halfWidth) || !Nonnegative(actorRadius)) return false;
            double reach = (double)halfWidth + actorRadius;
            return WithinSquared(SegmentDistanceSquared(px, py, ax, ay, bx, by), reach * reach);
        }

        // Exact disk-versus-filled-sector intersection. Expanding only the angle and
        // radius would incorrectly hit disks outside the sector's outer corners.
        public static bool Cone(float px, float py, float cx, float cy, float dx, float dy, float radius,
            float halfAngleDegrees, float actorRadius = 0f)
        {
            if (!Point(px, py) || !Point(cx, cy) || !Point(dx, dy) || !Nonnegative(radius) ||
                !Nonnegative(actorRadius) || !Nonnegative(halfAngleDegrees) || halfAngleDegrees > 180) return false;
            if (radius == 0 || halfAngleDegrees == 180) return Circle(px, py, cx, cy, radius, actorRadius);
            double directionLength = Math.Sqrt((double)dx * dx + (double)dy * dy);
            if (directionLength == 0) return false;
            double ux = dx / directionLength, uy = dy / directionLength;
            double x = (double)px - cx, y = (double)py - cy;
            double distance = Math.Sqrt(x * x + y * y);
            if (!Within(distance, (double)radius + actorRadius)) return false;
            if (distance == 0) return true;
            if (halfAngleDegrees == 0)
                return WithinSquared(SegmentDistanceSquared(x, y, 0, 0, ux * radius, uy * radius),
                    (double)actorRadius * actorRadius);
            double angle = halfAngleDegrees * (Math.PI / 180);
            double cosine = Math.Cos(angle), sine = Math.Sin(angle);
            double projection = x * ux + y * uy;
            if (projection >= distance * cosine) return true;
            double ax = (ux * cosine - uy * sine) * radius;
            double ay = (ux * sine + uy * cosine) * radius;
            double bx = (ux * cosine + uy * sine) * radius;
            double by = (-ux * sine + uy * cosine) * radius;
            double closest = Math.Min(SegmentDistanceSquared(x, y, 0, 0, ax, ay),
                SegmentDistanceSquared(x, y, 0, 0, bx, by));
            return WithinSquared(closest, (double)actorRadius * actorRadius);
        }

        private static double SegmentDistanceSquared(double px, double py, double ax, double ay, double bx, double by)
        {
            double dx = bx - ax, dy = by - ay, lengthSquared = dx * dx + dy * dy;
            double t = lengthSquared == 0 ? 0 : Math.Max(0, Math.Min(1, ((px - ax) * dx + (py - ay) * dy) / lengthSquared));
            double x = px - (ax + t * dx), y = py - (ay + t * dy);
            return x * x + y * y;
        }

        // Double intermediates prevent overflow for every finite float input. The
        // tiny relative allowance includes analytical boundaries after trig rounding.
        private static bool WithinSquared(double distanceSquared, double limitSquared) =>
            distanceSquared <= limitSquared + Roundoff * Math.Max(1, Math.Max(distanceSquared, limitSquared));
        private static bool Within(double distance, double limit) =>
            distance <= limit + Roundoff * Math.Max(1, Math.Max(distance, limit));
        private static bool Finite(float value) => !float.IsNaN(value) && !float.IsInfinity(value);
        private static bool Point(float x, float y) => Finite(x) && Finite(y);
        private static bool Nonnegative(float value) => Finite(value) && value >= 0;
        private static bool Positive(float value) => Finite(value) && value > 0;
    }
}
