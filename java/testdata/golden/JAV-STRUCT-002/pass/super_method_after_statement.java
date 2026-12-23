// java-kind: library

package com.example;

public class SuperMethodAfterStatement extends Base {
    SuperMethodAfterStatement() {
        init();
        super.reset();
    }

    void run() {
        check();
        super.run();
    }
}
