// java-kind: library

package com.example;

public class DeclaredThread {
    private static class Thread {
    }

    private static class Worker extends Thread {
    }

    public Object create() {
        return new Thread();
    }
}
