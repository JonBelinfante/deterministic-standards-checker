// java-kind: test

package com.example;

public class QualifiedOtherThreadTest {
    public void run() {
        com.example.concurrent.Thread.sleep(100);
    }
}
