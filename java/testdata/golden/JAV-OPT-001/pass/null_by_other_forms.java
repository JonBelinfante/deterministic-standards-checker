// java-kind: library

package com.example;

import java.util.List;

public class NullByOtherForms {
    public List<String> choose(boolean flag) {
        return flag ? null : List.of();
    }

    public List<String> hold() {
        List<String> none = null;
        return none;
    }
}
