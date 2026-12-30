// java-kind: test

package com.example;

public class TestKindTest {
    @Test
    void stepsOnce() {
        boolean ready = false;
        if (ready = check()) {
            step();
        }
    }

    boolean check() {
        return true;
    }

    void step() {
    }
}
