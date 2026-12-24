// java-kind: test

package com.example;

public class TestKindTest {
    @Test
    void picksTheSize() {
        boolean ready = true;
        boolean late = false;
        int size = ready ? 1 : late ? 2 : 0;
    }
}
