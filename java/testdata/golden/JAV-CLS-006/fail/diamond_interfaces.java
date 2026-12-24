// java-kind: library

package com.example;

interface Base {
    void run();
}

interface Left extends Base {
}

interface Right extends Base {
}

public class DiamondInterfaces implements Left, Right {
    public void run() {
    }
}
