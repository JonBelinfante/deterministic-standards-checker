// java-kind: library

package com.example;

class Base {
    void stop() {
    }
}

public class ExternalInterfaceWithoutOverride extends Base implements Runnable {
    void stop() {
    }

    public void run() {
    }
}
