// java-kind: test

package com.example;

public class TestKindTest {
    @Test
    void stepsForEachCode() {
        int code = 1;
        switch (code) {
            case 1:
                step();
                break;
            default:
                step();
        }
    }

    void step() {
    }
}
