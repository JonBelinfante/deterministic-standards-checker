// java-kind: test

package com.example;

public class TestKindTest {
    @Test
    void comparesBoxes() {
        Integer a = 1000;
        Integer b = 1000;
        if (a == b) {
            step();
        }
    }

    void step() {
    }
}
