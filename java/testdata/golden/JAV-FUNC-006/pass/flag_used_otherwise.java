// java-kind: library

package com.example;

public class FlagUsedOtherwise {
    private boolean stored;

    boolean keep(boolean compact) {
        assert compact;
        stored = compact;
        store(compact);
        return compact;
    }

    void store(boolean value) {
    }
}
