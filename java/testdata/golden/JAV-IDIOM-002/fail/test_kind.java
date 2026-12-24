// java-kind: test

package com.example;

public class TestKindTest {
    @Test
    void picksTheSize() {
        assertEquals(10, pick(1));
    }

    int pick(int code) {
        switch (code) {
            case 1 -> {
                return 10;
            }
            default -> {
                return 0;
            }
        }
    }
}
