// java-kind: test

package com.example;

public class TestKindTest {
    @Test
    void namesTheCode() {
        String label;
        switch (1) {
            case 1 -> label = "one";
            default -> label = "many";
        }
        assertEquals("one", label);
    }
}
