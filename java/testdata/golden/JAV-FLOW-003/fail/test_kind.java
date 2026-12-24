// java-kind: test

package com.example;

public class TestKindTest {
    @Test
    void checksTheCount() {
        check(1);
    }

    boolean check(int n) {
        if (n > 0) {
            return true;
        }
        return false;
    }
}
