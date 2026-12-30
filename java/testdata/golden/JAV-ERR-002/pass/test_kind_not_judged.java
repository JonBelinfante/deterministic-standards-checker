// java-kind: test

package com.example;

public class TestKindNotJudgedTest {
    public void run() {
        try {
            work();
        } catch (Exception e) {
            System.err.println("failed");
        }
    }

    private void work() {
    }
}
