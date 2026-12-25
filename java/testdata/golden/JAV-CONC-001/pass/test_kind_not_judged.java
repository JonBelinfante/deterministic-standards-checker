// java-kind: test

package com.example;

public class TestKindNotJudgedTest {
    public void run(Runnable task) {
        new Thread(task).start();
    }
}
