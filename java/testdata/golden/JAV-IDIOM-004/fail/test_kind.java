// java-kind: test

package com.example;

public class TestKindTest {
    @Test
    void checksTheLength() {
        measure("abc");
    }

    int measure(Object value) {
        if (value instanceof String) {
            return ((String) value).length();
        }
        return 0;
    }
}
