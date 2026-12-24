// java-kind: application

package com.example;

public class RuntimeExitOtherMethod {
    public static void main(String[] args) {
        stop();
    }

    private static void stop() {
        Runtime.getRuntime().exit(1);
    }
}
