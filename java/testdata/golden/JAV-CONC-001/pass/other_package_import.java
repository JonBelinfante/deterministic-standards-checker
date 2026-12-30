// java-kind: library

package com.example;

import com.example.concurrent.Thread;

public class OtherPackageImport {
    private static class Worker extends Thread {
    }

    public Thread create() {
        return new Thread();
    }
}
