// java-kind: library

package com.example;

public class QualifiedNew {
    public void run(Runnable task) {
        new java.lang.Thread(task).start();
    }
}
