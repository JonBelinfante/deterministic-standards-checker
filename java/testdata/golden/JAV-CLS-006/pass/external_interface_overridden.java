// java-kind: library

package com.example;

class Base {
    void stop() {
    }
}

public class ExternalInterfaceOverridden extends Base implements Runnable {
    @Override
    void stop() {
    }

    public void run() {
    }
}
