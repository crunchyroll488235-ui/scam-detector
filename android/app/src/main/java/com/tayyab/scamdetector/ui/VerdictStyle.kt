package com.tayyab.scamdetector.ui

import androidx.annotation.ColorRes
import androidx.annotation.DrawableRes
import androidx.annotation.StringRes
import com.tayyab.scamdetector.R
import com.tayyab.scamdetector.analysis.Verdict

/** How each result looks. Words and an icon carry the meaning, never the colour alone. */
enum class VerdictStyle(
    @param:StringRes val title: Int,
    @param:StringRes val explanation: Int,
    @param:DrawableRes val icon: Int,
    @param:ColorRes val color: Int,
) {
    SCAM(R.string.verdict_scam, R.string.verdict_scam_text, R.drawable.ic_warning, R.color.verdict_scam),
    LEGITIMATE(R.string.verdict_legitimate, R.string.verdict_legitimate_text, R.drawable.ic_check, R.color.verdict_legitimate),
    UNSURE(R.string.verdict_unsure, R.string.verdict_unsure_text, R.drawable.ic_info, R.color.verdict_unsure),
    NO_MODEL(R.string.verdict_no_model, R.string.verdict_no_model_text, R.drawable.ic_info, R.color.verdict_no_model);

    companion object {
        fun of(verdict: Verdict) = valueOf(verdict.name)
    }
}
