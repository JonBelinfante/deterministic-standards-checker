// java-kind: library

package com.example;

import java.lang.Thread;

public class ImportThread {
    public void run(Runnable task) {
        new Thread(task).start();
    }
}
