// java-kind: library

package com.example;

public class ChainedReceiver {
    public void run() throws Throwable {
        getItem().finalize();
    }
}
