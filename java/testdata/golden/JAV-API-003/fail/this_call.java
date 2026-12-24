// java-kind: library

package com.example;

public class ThisCall {
    public void run() throws Throwable {
        this.finalize();
    }
}
