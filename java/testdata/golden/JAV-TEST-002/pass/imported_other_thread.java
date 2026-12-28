// java-kind: test

package com.example;

import com.example.concurrent.Thread;

public class ImportedOtherThreadTest {
    public void run() {
        Thread.sleep(100);
    }
}
