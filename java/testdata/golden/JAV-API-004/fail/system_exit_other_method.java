// java-kind: application

package com.example;

public class SystemExitOtherMethod {
    public static void main(String[] args) {
        stop();
    }

    private static void stop() {
        System.exit(1);
    }
}
