// java-kind: library

package com.example;

public class ReceiverCall {
    public void run(Object item) throws Throwable {
        item.finalize();
    }
}
