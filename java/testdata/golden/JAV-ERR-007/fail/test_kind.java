// java-kind: test

package com.example;

public class TestKindTest {
    public int run() {
        try {
            work();
        } finally {
            return 1;
        }
    }

    private void work() {
    }
}
