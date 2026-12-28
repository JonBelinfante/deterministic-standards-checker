// java-kind: library

package com.example;

import java.text.SimpleDateFormat;

public interface NestedInInterface {
    class Holder {
        private SimpleDateFormat format = new SimpleDateFormat("yyyy-MM-dd");
    }
}
