// java-kind: library

package com.example;

public class StreamNotCalled {
    public void run() {
        Object reference = System.out.println;
        show(System.out);
    }

    private void show(Object stream) {
    }
}
