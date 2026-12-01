package es.jaie55.boatracing.track;

import org.bukkit.Location;
import org.bukkit.util.BoundingBox;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class GeometryTest {

    private static final BoundingBox BOX = new BoundingBox(0, 0, 0, 2, 2, 2);

    private static Location location(double x, double y, double z) {
        return new Location(null, x, y, z);
    }

    @Test
    void segmentThroughBoxIntersects() {
        assertTrue(Geometry.segmentIntersectsBox(location(-1, 1, 1), location(3, 1, 1), BOX));
    }

    @Test
    void segmentOutsideBoxDoesNotIntersect() {
        assertFalse(Geometry.segmentIntersectsBox(location(-1, 3, 1), location(3, 3, 1), BOX));
    }

    @Test
    void segmentStoppingBeforeBoxDoesNotIntersect() {
        assertFalse(Geometry.segmentIntersectsBox(location(-3, 1, 1), location(-1, 1, 1), BOX));
    }

    @Test
    void segmentStartingInsideBoxIntersects() {
        assertTrue(Geometry.segmentIntersectsBox(location(1, 1, 1), location(3, 1, 1), BOX));
    }

    @Test
    void diagonalSegmentMissingBoxDoesNotIntersect() {
        assertFalse(Geometry.segmentIntersectsBox(location(-1, -1, -1), location(-2, 2, -2), BOX));
    }

    @Test
    void diagonalSegmentCrossingBoxIntersects() {
        assertTrue(Geometry.segmentIntersectsBox(location(-1, -1, -1), location(3, 3, 3), BOX));
    }

    @Test
    void nullArgumentsDoNotIntersect() {
        assertFalse(Geometry.segmentIntersectsBox(null, location(1, 1, 1), BOX));
        assertFalse(Geometry.segmentIntersectsBox(location(1, 1, 1), null, BOX));
        assertFalse(Geometry.segmentIntersectsBox(location(1, 1, 1), location(2, 2, 2), null));
    }
}
