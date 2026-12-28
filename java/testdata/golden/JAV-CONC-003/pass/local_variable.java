// java-kind: library

package com.example;

import java.text.SimpleDateFormat;
import java.util.Date;

public class LocalVariable {
    public static String today() {
        SimpleDateFormat local = new SimpleDateFormat("yyyy-MM-dd");
        return local.format(new Date());
    }
}
