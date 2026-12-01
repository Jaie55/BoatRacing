package es.jaie55.boatracing.util;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;

class PerformanceProfileTest {

    @Test
    void nullFallsBackToBalanced() {
        assertEquals(PerformanceProfile.BALANCED, PerformanceProfile.from(null));
    }

    @Test
    void parsingIsCaseInsensitiveAndTrimsSpaces() {
        assertEquals(PerformanceProfile.LOW, PerformanceProfile.from(" low "));
        assertEquals(PerformanceProfile.HIGH, PerformanceProfile.from("HIGH"));
    }

    @Test
    void unknownValueFallsBackToBalanced() {
        assertEquals(PerformanceProfile.BALANCED, PerformanceProfile.from("turbo"));
    }

    @Test
    void lowProfileDoublesPeriodicIntervals() {
        assertEquals(20, PerformanceProfile.LOW.scaleTicks(10));
    }

    @Test
    void balancedAndHighKeepConfiguredIntervals() {
        assertEquals(10, PerformanceProfile.BALANCED.scaleTicks(10));
        assertEquals(10, PerformanceProfile.HIGH.scaleTicks(10));
    }

    @Test
    void scaleTicksNeverReturnsZero() {
        assertEquals(2, PerformanceProfile.LOW.scaleTicks(0));
        assertEquals(1, PerformanceProfile.BALANCED.scaleTicks(0));
    }
}
