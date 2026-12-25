package com.tayyab.scamdetector.ui

import android.content.Context
import android.graphics.Typeface
import android.text.SpannableString
import android.text.Spanned
import android.text.style.BackgroundColorSpan
import android.text.style.StyleSpan
import com.tayyab.scamdetector.R
import com.tayyab.scamdetector.analysis.SignMatch

/** Turns warning signs into words and marks for the Result screen. */
object SignText {
    private val titles = mapOf(
        "short_link" to R.string.sign_short_link, "link" to R.string.sign_link,
        "asks_secret" to R.string.sign_asks_secret, "threat" to R.string.sign_threat,
        "urgent" to R.string.sign_urgent, "prize" to R.string.sign_prize,
        "pay_first" to R.string.sign_pay_first, "easy_money" to R.string.sign_easy_money,
    )
    private val reasons = mapOf(
        "short_link" to R.string.sign_short_link_text, "link" to R.string.sign_link_text,
        "asks_secret" to R.string.sign_asks_secret_text, "threat" to R.string.sign_threat_text,
        "urgent" to R.string.sign_urgent_text, "prize" to R.string.sign_prize_text,
        "pay_first" to R.string.sign_pay_first_text, "easy_money" to R.string.sign_easy_money_text,
    )

    class Line(val title: String, val reason: String)

    /** One line per kind of sign, in the order of the rules file. */
    fun lines(context: Context, signs: List<SignMatch>): List<Line> = signs.map { it.sign }.distinct().map {
        Line(context.getString(titles.getValue(it)), context.getString(reasons.getValue(it)))
    }

    /** Marks each sign with a background and bold letters, so colour is not the only clue. */
    fun highlight(context: Context, message: String, signs: List<SignMatch>): CharSequence {
        val marked = SpannableString(message)
        for (sign in signs) {
            val color = BackgroundColorSpan(context.getColor(R.color.sign_mark))
            marked.setSpan(color, sign.start, sign.end, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
            marked.setSpan(StyleSpan(Typeface.BOLD), sign.start, sign.end, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
        }
        return marked
    }
}
