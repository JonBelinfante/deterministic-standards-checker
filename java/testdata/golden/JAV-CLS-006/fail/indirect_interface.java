// java-kind: library

package com.example;

interface Base {
    void run();
}

interface Sub extends Base {
}

public class IndirectInterface implements Sub {
    public void run() {
    }
}
