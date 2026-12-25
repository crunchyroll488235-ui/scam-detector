package com.tayyab.scamdetector.ui

import android.text.format.DateUtils
import android.view.LayoutInflater
import android.view.ViewGroup
import androidx.recyclerview.widget.DiffUtil
import androidx.recyclerview.widget.ListAdapter
import androidx.recyclerview.widget.RecyclerView
import com.tayyab.scamdetector.R
import com.tayyab.scamdetector.data.HistoryItem
import com.tayyab.scamdetector.databinding.ItemHistoryBinding

/** Draws one row per checked message. Used on the Home and History screens. */
class HistoryAdapter(private val onClick: (HistoryItem) -> Unit) :
    ListAdapter<HistoryItem, HistoryAdapter.Row>(SameItem) {

    class Row(val views: ItemHistoryBinding) : RecyclerView.ViewHolder(views.root)

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int) =
        Row(ItemHistoryBinding.inflate(LayoutInflater.from(parent.context), parent, false))

    override fun onBindViewHolder(row: Row, position: Int) {
        val item = getItem(position)
        val style = VerdictStyle.of(item.verdict)
        val context = row.itemView.context
        row.views.message.showMessage(item.text)
        row.views.verdict.setText(style.title)
        row.views.verdict.setTextColor(context.getColor(style.color))
        row.views.icon.setImageResource(style.icon)
        row.views.icon.setColorFilter(context.getColor(style.color))
        val now = System.currentTimeMillis()
        row.views.time.text = if (now - item.checkedAt < DateUtils.MINUTE_IN_MILLIS) context.getString(R.string.just_now)
            else DateUtils.getRelativeTimeSpanString(item.checkedAt, now, DateUtils.MINUTE_IN_MILLIS)
        row.itemView.setOnClickListener { onClick(item) }
    }

    private object SameItem : DiffUtil.ItemCallback<HistoryItem>() {
        override fun areItemsTheSame(a: HistoryItem, b: HistoryItem) = a.id == b.id
        override fun areContentsTheSame(a: HistoryItem, b: HistoryItem) = a == b
    }
}
