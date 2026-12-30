// java-kind: library

package com.example;

class PackagePrivateClass {
    private int count;

    public synchronized void increment() {
        count++;
    }
}
